"""Run the pinned Linux FreeCAD console and publish only verified candidates."""

import argparse
import ctypes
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
REFERENCE = PROJECT.parent / "modular_shoe_rack"
BODY_GROUPS = runpy.run_path(str(PROJECT / "src/parameters.py"))["BODY_GROUPS"]
BODIES = tuple(body for group in BODY_GROUPS.values() for body in group)
if len(BODIES) != 9 or len(set(BODIES)) != 9 or not all(body.isidentifier() for body in BODIES):
    raise RuntimeError(f"Expected nine distinct kit body names, got {BODIES}")
MODEL = Path("models/modular_shoe_rack_stabilizers.FCStd")
REPORT = Path("reports/validation.json")
STEP = Path("exports/modular_shoe_rack_stabilizers.step")
EXPORTS = (*(Path("exports") / f"{body}.stl" for body in BODIES), STEP)
OUTPUTS = (MODEL, *EXPORTS)
CURRENT_INVENTORY = frozenset(map(str, OUTPUTS))
RUNTIME = Path(".local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage")
RUNTIME_HASH = "e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2"
TIME_LIMIT = {"build": 180, "validate": 600}
COMPLETION_MARKER = "STABILIZER_COMPLETE"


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
    path = PROJECT / relative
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


def preflight():
    documents = native_files()
    unexpected = documents - {MODEL}
    if unexpected:
        paths = ", ".join(sorted(str(path) for path in unexpected))
        raise RuntimeError(f"Unexpected native document(s): {paths}. Decide whether to keep the edits.")
    project_directory("reports")
    installed = set()
    for folder in ("models", "exports"):
        directory = project_directory(folder)
        if directory.exists():
            installed.update(str(path.relative_to(PROJECT)) for path in directory.iterdir())
    report = PROJECT / REPORT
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
            or frozenset(recorded) != CURRENT_INVENTORY
        ):
            raise ValueError("the report does not name the exact validated kit set")
        if installed != recorded.keys():
            raise ValueError("the installed inventory differs from the validated report")
        hashes = {path: file_hash(PROJECT / path) for path in recorded}
        if recorded != hashes:
            raise ValueError("the current files differ from recorded outputs")
    except (OSError, KeyError, TypeError, ValueError, RuntimeError) as error:
        raise RuntimeError(
            "Existing outputs lack matching validated provenance. Preserve them and "
            f"decide whether to keep the edits before proceeding ({error})."
        ) from error
    return {**hashes, str(REPORT): report_hash}


def previous_output_record(previous, stage, mode):
    if not previous:
        return {"inventory": "empty", "disposition": "none", "sha256": {}}
    record = {"inventory": "nine-stl", "disposition": "preserved", "sha256": previous}
    if mode == "validate":
        record.update(
            disposition="retained",
            path=str((stage / "previous").relative_to(PROJECT)),
        )
    return record


def source_hashes():
    sources = [
        *sorted((PROJECT / "src").rglob("*.py")),
        PROJECT / "scripts/build.sh",
        PROJECT / "scripts/validate.sh",
        *sorted((REFERENCE / "src").rglob("*.py")),
    ]
    if REFERENCE.is_symlink() or not (REFERENCE / "src/main.py").is_file():
        raise RuntimeError(f"Missing neighboring rack sources at {REFERENCE}")
    return {os.path.relpath(path, PROJECT): file_hash(path) for path in sources}


def reference_output_hashes():
    """Identify any published rack set without opening it in FreeCAD."""
    record = {}
    for folder in ("models", "exports", "reports"):
        directory = REFERENCE / folder
        if directory.is_symlink() or (path_exists(directory) and not directory.is_dir()):
            raise RuntimeError(f"Expected a rack-local directory at {directory}")
        if folder == "reports":
            report = REFERENCE / REPORT
            record[str(REPORT)] = file_hash(report) if path_exists(report) else None
        else:
            record[folder] = (
                {path.name: file_hash(path) for path in sorted(directory.iterdir())}
                if directory.exists() else None
            )
    return record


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
    status = read_git("status", "--porcelain=v1", "--untracked-files=all", "--", ".", str(REFERENCE))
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


def run_freecad(stage, log, mode, deadline, execution, scratch):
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
        "STABILIZER_MODE": mode,
        "STABILIZER_STAGE": str(stage),
    }
    # Keep module loading in the AppImage and the project's authoritative source.
    child_env = os.environ.copy()
    for key in ("PYTHONHOME", "PYTHONPATH", "PYTHONPYCACHEPREFIX", "RACK_MODE", "RACK_STAGE"):
        child_env.pop(key, None)
    child_env.update(env)
    # FreeCAD imports command-line .py files by basename. Its AddonManager
    # already provides a "main" module, so use an unambiguous entry point.
    entry = stage / "stabilizer_console.py"
    entry.write_text(
        "import os, runpy, sys\n"
        "sys.pycache_prefix = os.path.join(os.environ['STABILIZER_STAGE'], 'bytecode')\n"
        "sys.dont_write_bytecode = True\n"
        "runpy.run_path('src/main.py')\n",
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
    execution["completion_marker"] = COMPLETION_MARKER in (line.strip() for line in output.splitlines())
    if process.returncode != 0 or not execution["completion_marker"]:
        raise RuntimeError(f"FreeCAD failed or did not emit {COMPLETION_MARKER}")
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


def publish(stage, report, previous, deadline):
    if report["status"] != "validated" or report["outputs"].keys() != CURRENT_INVENTORY:
        raise RuntimeError("Publication requires a validated nine-STL kit candidate")
    baseline = stage / "baseline"
    staged_report = stage / "validation.json"
    write_json(staged_report, report)
    report_digest = digest(staged_report)
    backup = stage / "previous"
    backup.mkdir()
    reports = project_directory("reports")
    moves = [
        (staged_report, PROJECT / REPORT, backup / "validation.json"),
        (baseline / "models", PROJECT / "models", backup / "models"),
        (baseline / "exports", PROJECT / "exports", backup / "exports"),
    ]
    if preflight() != previous:
        raise RuntimeError("Published outputs changed during FreeCAD execution; preserve and inspect them.")
    remaining(deadline)
    withdrawn = []
    installed = []
    previous_verified = False
    try:
        reports.mkdir(exist_ok=True)
        # Withdraw the old record before swapping files and publish the new record last.
        for _, destination, saved in moves:
            if path_exists(destination):
                withdrawn.append((destination, saved))
                move_exclusive(destination, saved)
        check_withdrawn(backup, previous)
        previous_verified = True
        remaining(deadline)
        for candidate, destination, _ in (*moves[1:], moves[0]):
            installed.append((candidate, destination))
            move_exclusive(candidate, destination)
        if preflight() != {**report["outputs"], str(REPORT): report_digest}:
            raise RuntimeError("Installed outputs differ from the validated candidate")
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
            if not path_exists(saved) or (destination == PROJECT / REPORT and rollback_errors):
                continue
            try:
                move_exclusive(saved, destination)
            except OSError as rollback_error:
                rollback_errors.append(str(rollback_error))
        if previous_verified and not rollback_errors:
            try:
                if preflight() != previous:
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


def run(mode):
    deadline = time.monotonic() + TIME_LIMIT[mode]
    project_directory("staging").mkdir(exist_ok=True)
    project_directory("logs").mkdir(exist_ok=True)
    lock = PROJECT / "staging/.runner.lock"
    with open(lock, "a", opener=open_lock) as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another FreeCAD command is running in this project.") from error
        run_locked(mode, deadline)


def run_locked(mode, deadline):
    prefix = datetime.now(timezone.utc).strftime(f"{mode}-%Y%m%dT%H%M%SZ-")
    stage = Path(tempfile.mkdtemp(prefix=prefix, dir=PROJECT / "staging"))
    log = PROJECT / "logs" / stage.name
    log.mkdir()
    execution = {
        "mode": mode,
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
    try:
        previous = preflight()
        sources = source_hashes()
        source_identity = git_identity(deadline)
        reference_before = reference_output_hashes()
        execution["reference_outputs_before"] = reference_before
        try:
            # Discard only the private temporary AppImage extraction after exit.
            with tempfile.TemporaryDirectory(dir=stage) as scratch:
                run_freecad(stage, log, mode, deadline, execution, scratch)
        finally:
            execution["reference_outputs_after"] = reference_output_hashes()
        if execution["reference_outputs_after"] != reference_before:
            raise RuntimeError("Published rack reference outputs changed during FreeCAD execution")
        result = candidate_result(stage)
        if mode == "validate":
            cases = result["results"]["widths"]
            unresolved = [
                f"W{width}: {', '.join(case['fit'].get('unresolved', []))}"
                for width, case in cases.items() if case["fit"].get("passed") is not True
            ]
            if unresolved:
                raise RuntimeError("Required fit evidence is incomplete. " + "; ".join(unresolved))
        output_paths = OUTPUTS if mode == "validate" else (MODEL,)
        baseline = stage / "baseline"
        for directory in (baseline, baseline / "models", baseline / "exports"):
            if directory.is_symlink():
                raise RuntimeError(f"Staged output path is a symlink: {directory}")
        hashes = {str(path): file_hash(baseline / path) for path in output_paths}
        if source_hashes() != sources:
            raise RuntimeError("Kit or rack reference source changed during FreeCAD execution")
        if mode == "validate":
            for name in ("models", "exports"):
                expected = {path.name for path in OUTPUTS if path.parent.name == name}
                directory = stage / "baseline" / name
                if {path.name for path in directory.iterdir()} != expected:
                    raise RuntimeError(f"Incomplete or unexpected staged output set in {directory}")
        remaining(deadline)
        report = {
            **result,
            "execution": execution,
            "source": {**source_identity, "sha256": sources},
            "outputs": hashes,
            "previous_outputs": previous_output_record(previous, stage, mode),
            "status": "validated" if mode == "validate" else "staged",
        }
        write_json(log / "run.json", report)
        if mode == "validate":
            publish(stage, report, previous, deadline)
        elif preflight() != previous:
            raise RuntimeError("Published kit outputs changed during FreeCAD execution")
    except (Exception, KeyboardInterrupt) as error:
        if isinstance(error, TimeoutError):
            execution["timed_out"] = True
        write_json(log / "run.json", {
            "execution": execution,
            "status": "failed",
            "error": str(error) or type(error).__name__,
        })
        raise RuntimeError(f"{str(error) or type(error).__name__}. See {log}") from error
    print(f"{mode} complete. See {log / 'run.json'}")


def interrupt(signum, _frame):
    raise KeyboardInterrupt(signal.Signals(signum).name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=TIME_LIMIT)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, interrupt)
    try:
        run(args.mode)
    except (Exception, KeyboardInterrupt) as error:
        print(str(error) or type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
