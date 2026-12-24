"""Run the pinned Linux FreeCAD console and publish only verified candidates."""

import argparse
import ctypes
from dataclasses import dataclass
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import runpy
import signal
import subprocess
import sys
import tempfile
import time

PROJECT = Path(__file__).resolve().parents[1]
BODIES = runpy.run_path(str(PROJECT / "src/parameters.py"))["BODIES"]
LEGACY_BODIES = ("FrameLeft", "FrameRight", "RailFront", "RailRear")
if BODIES != (*LEGACY_BODIES, "GridFloor"):
    raise RuntimeError(f"Expected the five approved body names, got {BODIES}")
REPORT = Path("reports/validation.json")
RUNTIME = Path(".local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage")
RUNTIME_HASH = "e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2"
TIME_LIMIT = {"build": 180, "validate": 600}
KIT_COMPONENTS = frozenset({"rail_lock.py", "rear_stabilizer.py", "stack_clip.py"})
CORNERS = ("FL", "FR", "RL", "RR")
KIT_BODIES = (
    *(f"RailLock{corner}" for corner in CORNERS),
    "RearStabilizer",
    *(f"StackClip{corner}" for corner in CORNERS),
)


@dataclass(frozen=True)
class Configuration:
    name: str
    root: Path
    filename: str
    bodies: tuple
    inventory_name: str
    console: str
    entry: str
    environment_prefix: str
    completion_marker: str

    @property
    def model(self):
        return Path("models") / f"{self.filename}.FCStd"

    def outputs_for(self, bodies):
        return (
            self.model,
            *(Path("exports") / f"{body}.stl" for body in bodies),
            Path("exports") / f"{self.filename}.step",
        )

    @property
    def outputs(self):
        return self.outputs_for(self.bodies)

    @property
    def inventories(self):
        inventories = {frozenset(map(str, self.outputs)): self.inventory_name}
        if self.root == Path("."):
            inventories[frozenset(map(str, self.outputs_for(LEGACY_BODIES)))] = "four-stl"
        return inventories


BASE = Configuration(
    "base", Path("."), "modular_shoe_rack", BODIES, "five-stl",
    "rack_console", "src/main.py", "RACK", "RACK_COMPLETE",
)
KIT = Configuration(
    "stabilizers", Path("artifacts/stabilizers"), "modular_shoe_rack_stabilizers",
    KIT_BODIES, "nine-stl", "stabilizer_console", "src/stabilizers/main.py",
    "STABILIZER", "STABILIZER_COMPLETE",
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def path_exists(path):
    return path.exists() or path.is_symlink()


def file_hash(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError(f"Expected a nonempty regular file at {path}")
    return digest(path)


def project_directory(relative):
    path = PROJECT
    for part in Path(relative).parts:
        path /= part
        if path.is_symlink() or (path_exists(path) and not path.is_dir()):
            raise RuntimeError(f"Expected a project-local directory at {path}")
    return path


def raise_scan_error(error):
    raise error


def native_files():
    """Find documents even at ignored paths, without following symlinks."""
    documents = set()
    for current, dirs, files in os.walk(PROJECT, onerror=raise_scan_error):
        folder = Path(current)
        if folder == PROJECT and "staging" in dirs:
            dirs.remove("staging")
        for name in (*dirs, *files):
            if name.lower().endswith(".fcstd"):
                documents.add((folder / name).relative_to(PROJECT))
    return documents


def check_native_documents():
    unexpected = native_files() - {config.root / config.model for config in (BASE, KIT)}
    if unexpected:
        paths = ", ".join(sorted(str(path) for path in unexpected))
        raise RuntimeError(f"Unexpected native document(s): {paths}. Decide whether to keep the edits.")


def installed_outputs(config):
    root = project_directory(config.root)
    project_directory(config.root / "reports")
    installed = set()
    for folder in ("models", "exports"):
        directory = project_directory(config.root / folder)
        if directory.exists():
            installed.update(str(path.relative_to(root)) for path in directory.iterdir())
    report = root / REPORT
    if not installed and not path_exists(report):
        return {}
    try:
        report_hash = file_hash(report)
        contents = report.read_bytes()
        if hashlib.sha256(contents).hexdigest() != report_hash:
            raise ValueError("the report changed while being read")
        record = json.loads(contents.decode("utf-8"))
        recorded = record["outputs"]
        if (
            record["status"] != "validated"
            or not isinstance(recorded, dict)
            or frozenset(recorded) not in config.inventories
        ):
            raise ValueError("the report does not name a supported validated inventory")
        if installed != recorded.keys():
            raise ValueError("the installed inventory differs from the validated report")
        hashes = {path: file_hash(root / path) for path in recorded}
        if recorded != hashes:
            raise ValueError("the current files differ from recorded outputs")
    except (OSError, KeyError, TypeError, ValueError, RuntimeError) as error:
        raise RuntimeError(
            f"Existing {config.name} outputs lack matching validated provenance. Preserve them and "
            f"decide whether to keep the edits before proceeding ({error})."
        ) from error
    return {**hashes, str(REPORT): report_hash}


def preflight():
    check_native_documents()
    return {config.name: installed_outputs(config) for config in (BASE, KIT)}


def previous_output_record(config, previous, stage, mode):
    if not previous:
        return {"inventory": "empty", "disposition": "none", "sha256": {}}
    inventory = config.inventories[frozenset(previous.keys() - {str(REPORT)})]
    record = {"inventory": inventory, "disposition": "preserved", "sha256": previous}
    if mode == "validate":
        record.update(
            disposition="retained",
            path=str((stage / "previous").relative_to(PROJECT)),
        )
    return record


def source_hashes(config):
    source_dir = PROJECT / "src"
    sources = []
    for path in sorted(source_dir.rglob("*.py")):
        relative = path.relative_to(source_dir)
        accessory = relative.parts[0] == "stabilizers" or (
            relative.parent == Path("components") and relative.name in KIT_COMPONENTS
        )
        if config is KIT or not accessory:
            sources.append(path)
    sources.extend((PROJECT / "scripts/build.sh", PROJECT / "scripts/validate.sh"))
    return {str(path.relative_to(PROJECT)): file_hash(path) for path in sources}


def git_identity(deadline):
    def read_git(*args):
        return subprocess.run(
            ["git", "--no-optional-locks", *args],
            cwd=PROJECT,
            capture_output=True,
            text=True,
            timeout=min(5, remaining(deadline)),
            check=False,
        )

    revision = read_git("rev-parse", "HEAD")
    if revision.returncode:
        return {"revision": None, "dirty": None, "error": revision.stderr.strip()}
    status = read_git("status", "--porcelain=v1", "--untracked-files=all", "--", ".")
    status.check_returncode()
    return {
        "revision": revision.stdout.strip(),
        "dirty": bool(status.stdout),
        "status": status.stdout.splitlines(),
    }


def remaining(deadline):
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise TimeoutError("The command exhausted its execution budget.")
    return seconds


def terminate_group(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    end = time.monotonic() + 10
    while time.monotonic() < end:
        process.poll()
        try:
            os.killpg(process.pid, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait()


def run_freecad(config, stage, log, mode, deadline, execution, scratch):
    executable = Path.home() / RUNTIME
    host = os.uname()
    execution["host"] = {"system": host.sysname, "release": host.release, "machine": host.machine}
    if not os.access(executable, os.X_OK) or digest(executable) != RUNTIME_HASH:
        raise RuntimeError(f"Install the verified, executable Linux FreeCAD 26.3 at {executable}")
    private = {}
    for key, name in (
        ("HOME", "home"), ("XDG_CONFIG_HOME", "config"),
        ("XDG_CACHE_HOME", "cache"), ("XDG_DATA_HOME", "data"),
    ):
        directory = stage / name
        directory.mkdir()
        private[key] = str(directory)
    env = {
        **private,
        "TMPDIR": scratch,
        "APPIMAGE_EXTRACT_AND_RUN": "1",
        "FREECAD_QT_QPA_PLATFORM": "offscreen",
        "PYTHONDONTWRITEBYTECODE": "1",
        f"{config.environment_prefix}_MODE": mode,
        f"{config.environment_prefix}_STAGE": str(stage),
    }
    # Keep module loading in the AppImage and the project's authoritative source.
    child_env = os.environ.copy()
    for key in (
        "PYTHONHOME", "PYTHONPATH", "PYTHONPYCACHEPREFIX",
        "RACK_MODE", "RACK_STAGE", "STABILIZER_MODE", "STABILIZER_STAGE",
    ):
        child_env.pop(key, None)
    child_env.update(env)
    # FreeCAD imports command-line .py files by basename. Its AddonManager
    # already provides a "main" module, so use an unambiguous entry point.
    entry = stage / f"{config.console}.py"
    entry.write_text(
        "import os, runpy, sys\n"
        f"sys.pycache_prefix = os.path.join(os.environ['{config.environment_prefix}_STAGE'], 'bytecode')\n"
        "sys.dont_write_bytecode = True\n"
        f"runpy.run_path({config.entry!r})\n",
        encoding="utf-8",
    )
    execution["bootstrap"] = entry.read_text(encoding="utf-8")
    command = [str(executable), "-c", str(entry)]
    execution.update(
        command=command, cwd=str(PROJECT), environment=env, stdin="/dev/null",
        runtime_sha256=RUNTIME_HASH,
    )
    with (log / "stdout.log").open("wb") as stdout, (log / "stderr.log").open("wb") as stderr:
        remaining(deadline)
        process = subprocess.Popen(
            command, cwd=PROJECT, env=child_env, stdin=subprocess.DEVNULL,
            stdout=stdout, stderr=stderr, start_new_session=True,
        )
        try:
            process.wait(timeout=remaining(deadline))
        except (subprocess.TimeoutExpired, TimeoutError, KeyboardInterrupt) as error:
            execution["timed_out"] = not isinstance(error, KeyboardInterrupt)
            terminate_group(process)
            raise
        finally:
            execution["exit_status"] = process.returncode
    output = (log / "stdout.log").read_text(encoding="utf-8", errors="replace")
    errors = (log / "stderr.log").read_text(encoding="utf-8", errors="replace")
    execution["completion_marker"] = config.completion_marker in (line.strip() for line in output.splitlines())
    if process.returncode != 0 or not execution["completion_marker"]:
        raise RuntimeError(f"FreeCAD failed or did not emit {config.completion_marker}")
    if "Traceback (most recent call last):" in output + errors:
        raise RuntimeError("FreeCAD logged an unhandled Python error")


def candidate_result(stage):
    result_path = stage / "result.json"
    if result_path.is_symlink() or not result_path.is_file():
        raise RuntimeError("FreeCAD did not produce the staged result.json")
    result = json.loads(result_path.read_text(encoding="utf-8"))
    runtime = result["runtime"]
    if not isinstance(runtime, list) or [str(item) for item in runtime[:2]] != ["26", "3"]:
        raise RuntimeError(f"Unexpected FreeCAD version: {runtime}")
    for key in ("parameters", "criteria", "results"):
        if not isinstance(result[key], (dict, list)) or not result[key]:
            raise RuntimeError(f"Missing FreeCAD result evidence: {key}")
    if not isinstance(result["pending"], (dict, list)):
        raise RuntimeError("Missing FreeCAD pending evidence")
    return result


def move_exclusive(source, destination):
    """Linux renameat2 with RENAME_NOREPLACE prevents racing saves being replaced."""
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    at_fdcwd = -100
    if rename(at_fdcwd, os.fsencode(source), at_fdcwd, os.fsencode(destination), 1):
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), destination)


def check_withdrawn(backup, previous):
    """Catch edits saved after preflight but before the directory rename."""
    actual = {}
    for folder in ("models", "exports"):
        directory = backup / folder
        if directory.is_symlink():
            raise RuntimeError(f"Unexpected symlink at {directory}")
        if directory.exists():
            for path in directory.iterdir():
                actual[str(path.relative_to(backup))] = file_hash(path)
    record = backup / REPORT.name
    if path_exists(record):
        actual[str(REPORT)] = file_hash(record)
    if actual != previous:
        raise RuntimeError("Prior files changed during publication. Decide whether to keep edits.")


def publish(config, stage, report, previous, deadline):
    current_inventory = frozenset(map(str, config.outputs))
    if report["status"] != "validated" or report["outputs"].keys() != current_inventory:
        raise RuntimeError(f"Publication requires a validated {config.inventory_name} candidate")
    baseline = stage / "baseline"
    staged_report = stage / "validation.json"
    write_json(staged_report, report)
    report_digest = digest(staged_report)
    backup = stage / "previous"
    backup.mkdir()
    reports = project_directory(config.root / "reports")
    root = reports.parent
    moves = [
        (staged_report, root / REPORT, backup / "validation.json"),
        (baseline / "models", root / "models", backup / "models"),
        (baseline / "exports", root / "exports", backup / "exports"),
    ]
    if preflight() != previous:
        raise RuntimeError("Published outputs changed during FreeCAD execution; preserve and inspect them.")
    remaining(deadline)
    expected = {**previous, config.name: {**report["outputs"], str(REPORT): report_digest}}
    withdrawn = []
    installed = []
    previous_verified = False
    try:
        reports.mkdir(parents=True, exist_ok=True)
        # Withdraw the old record before swapping files and publish the new record last.
        for _, destination, saved in moves:
            if path_exists(destination):
                withdrawn.append((destination, saved))
                move_exclusive(destination, saved)
        check_withdrawn(backup, previous[config.name])
        previous_verified = True
        remaining(deadline)
        for candidate, destination, _ in (*moves[1:], moves[0]):
            installed.append((candidate, destination))
            move_exclusive(candidate, destination)
        if preflight() != expected:
            raise RuntimeError("Installed outputs changed or differ from the validated candidate")
        remaining(deadline)
    except BaseException as error:
        rollback_errors = []
        for candidate, destination in reversed(installed):
            if path_exists(candidate):
                continue
            try:
                move_exclusive(destination, candidate)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        for destination, saved in reversed(withdrawn):
            if not path_exists(saved) or (destination == root / REPORT and rollback_errors):
                continue
            try:
                move_exclusive(saved, destination)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        if previous_verified and not rollback_errors:
            try:
                if installed_outputs(config) != previous[config.name]:
                    raise RuntimeError("Restored outputs differ from the previous validated set")
            except (OSError, RuntimeError) as rollback_error:
                rollback_errors.append(str(rollback_error))
        if rollback_errors:
            raise RuntimeError(
                f"Publication failed ({error}). Recovery data at {backup}; "
                f"rollback errors: {'; '.join(rollback_errors)}"
            ) from error
        raise


def open_lock(path, flags):
    return os.open(path, flags | os.O_NOFOLLOW, mode=0o600)


def run(config, mode):
    deadline = time.monotonic() + TIME_LIMIT[mode]
    project_directory("staging").mkdir(exist_ok=True)
    project_directory("logs").mkdir(exist_ok=True)
    lock = PROJECT / "staging/.runner.lock"
    with open(lock, "a", opener=open_lock) as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another FreeCAD command is running in this project.") from error
        run_locked(config, mode, deadline)


def run_locked(config, mode, deadline):
    tag = f"{config.name}-{mode}" if config is KIT else mode
    prefix = datetime.now(timezone.utc).strftime(f"{tag}-%Y%m%dT%H%M%SZ-")
    stage = Path(tempfile.mkdtemp(prefix=prefix, dir=PROJECT / "staging"))
    log = PROJECT / "logs" / stage.name
    log.mkdir()
    execution = {
        "mode": mode,
        "configuration": config.name,
        "output_root": str(config.root),
        "launcher": sys.orig_argv,
        "run_id": stage.name,
        "staging": str(stage.relative_to(PROJECT)),
        "limit_seconds": TIME_LIMIT[mode],
        "timed_out": False,
        "exit_status": None,
        "completion_marker": False,
        "logs": {name: str((log / f"{name}.log").relative_to(PROJECT)) for name in ("stdout", "stderr")},
        "run_report": str((log / "run.json").relative_to(PROJECT)),
    }
    for name in ("stdout.log", "stderr.log"):
        (log / name).touch()
    opposite = KIT if config is BASE else BASE
    opposite_evidence = {"configuration": opposite.name, "output_root": str(opposite.root)}
    execution["opposite_outputs"] = opposite_evidence
    failure_evidence = {}
    try:
        previous = preflight()
        opposite_evidence["before"] = previous[opposite.name]
        sources = source_hashes(config)
        source = {**git_identity(deadline), "sha256": sources}
        failure_evidence["source"] = source
        # Discard only the private temporary AppImage extraction after exit.
        with tempfile.TemporaryDirectory(dir=stage) as scratch:
            run_freecad(config, stage, log, mode, deadline, execution, scratch)
        after = preflight()
        opposite_evidence["after"] = after[opposite.name]
        if after != previous:
            raise RuntimeError("Published outputs changed during FreeCAD execution")
        result = candidate_result(stage)
        output_paths = config.outputs if mode == "validate" else (config.model,)
        baseline = stage / "baseline"
        for directory in (baseline, baseline / "models", baseline / "exports"):
            if directory.is_symlink():
                raise RuntimeError(f"Staged output path is a symlink: {directory}")
        hashes = {str(path): file_hash(baseline / path) for path in output_paths}
        if source_hashes(config) != sources:
            raise RuntimeError("Project source changed during FreeCAD execution")
        if mode == "validate":
            for name in ("models", "exports"):
                expected = {path.name for path in config.outputs if path.parent.name == name}
                directory = stage / "baseline" / name
                if {path.name for path in directory.iterdir()} != expected:
                    raise RuntimeError(f"Incomplete or unexpected staged output set in {directory}")
        failure_evidence["candidate"] = {
            "result_sha256": file_hash(stage / "result.json"),
            "baseline_output_sha256": hashes,
        }
        if config is KIT and mode == "validate":
            cases = result["results"]["widths"]
            unresolved = [
                f"W{width}: {', '.join(case['fit'].get('unresolved', []))}"
                for width, case in cases.items() if case["fit"].get("passed") is not True
            ]
            if unresolved:
                raise RuntimeError("Required fit evidence is incomplete. " + "; ".join(unresolved))
        remaining(deadline)
        report = {
            **result,
            "execution": execution,
            "source": source,
            "outputs": hashes,
            "previous_outputs": previous_output_record(config, previous[config.name], stage, mode),
            "status": "validated" if mode == "validate" else "staged",
        }
        write_json(log / "run.json", report)
        if mode == "validate":
            publish(config, stage, report, previous, deadline)
        elif preflight() != previous:
            raise RuntimeError("Published outputs changed before the staged build completed")
    except (Exception, KeyboardInterrupt) as error:
        if isinstance(error, TimeoutError):
            execution["timed_out"] = True
        if "before" in opposite_evidence:
            try:
                opposite_evidence["after"] = installed_outputs(opposite)
                if opposite_evidence["after"] != opposite_evidence["before"]:
                    error = RuntimeError(f"{error}. Published {opposite.name} outputs changed")
            except (OSError, RuntimeError) as inspection_error:
                opposite_evidence["after_error"] = str(inspection_error)
                error = RuntimeError(f"{error}. Could not recheck {opposite.name} outputs: {inspection_error}")
        write_json(log / "run.json", {
            **failure_evidence,
            "execution": execution,
            "status": "failed",
            "error": str(error) or type(error).__name__,
        })
        raise RuntimeError(f"{str(error) or type(error).__name__}. See {log}") from error
    print(f"{mode} complete. See {log / 'run.json'}")


def interrupt(signum, _frame):
    raise KeyboardInterrupt(signal.Signals(signum).name)


def main(config=BASE):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=TIME_LIMIT)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, interrupt)
    try:
        if config is KIT:
            groups = runpy.run_path(str(PROJECT / "src/stabilizers/parameters.py"))["BODY_GROUPS"]
            kit_bodies = tuple(body for group in groups.values() for body in group)
            if kit_bodies != KIT.bodies:
                raise RuntimeError(f"Expected the nine approved kit body names, got {kit_bodies}")
        run(config, args.mode)
    except (Exception, KeyboardInterrupt) as error:
        print(str(error) or type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
