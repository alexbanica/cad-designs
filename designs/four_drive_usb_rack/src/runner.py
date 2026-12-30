"""Run bounded FreeCAD console builds and hand verified results to publication."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from uuid import uuid4

from parameters import guide_height
import publication


PROJECT = Path(__file__).resolve().parents[1]
APPIMAGE = Path(".local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage")
APPIMAGE_SHA256 = "e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2"
VERSION = ["26", "3"]
IMPORTS = ("Part", "Sketcher", "PartDesign", "Mesh")
BUDGET = {"build": 300, "validate": 900}
COMPLETION = "FOUR_DRIVE_RACK_COMPLETE"


def remaining(deadline):
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise TimeoutError("The four-drive rack command exhausted its execution budget.")
    return seconds


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def runtime_identity(stage, execution):
    host = os.uname()
    execution["host"] = {"system": host.sysname, "release": host.release, "machine": host.machine}
    if host.sysname != "Linux" or host.machine != "x86_64" or "microsoft" not in host.release.lower():
        raise RuntimeError("The four-drive rack runner requires Linux x86_64 inside WSL.")

    executable = Path.home() / APPIMAGE
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise RuntimeError(f"Expected the executable FreeCAD 26.3 AppImage at {executable}")
    with executable.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    free = shutil.disk_usage(stage).free
    appimage_size = executable.stat().st_size
    execution["runtime"] = {
        "path": str(executable),
        "sha256": digest,
        "appimage_bytes": appimage_size,
        "free_staging_bytes": free,
    }
    if digest != APPIMAGE_SHA256:
        raise RuntimeError(f"FreeCAD AppImage at {executable} differs from the verified runtime.")
    if free < appimage_size:
        raise RuntimeError(f"Insufficient space for FreeCAD extraction in {stage}")
    return executable


def write_bootstrap(stage, action):
    # FreeCAD imports command-line files by basename and can preload "main".
    entry = stage / f"four_drive_rack_console_{uuid4().hex}.py"
    entry.write_text(
        "import importlib, json, runpy, sys\n"
        "from pathlib import Path\n"
        f"stage = Path({str(stage)!r})\n"
        "sys.dont_write_bytecode = True\n"
        "sys.pycache_prefix = str(stage / 'bytecode')\n"
        f"sys.path.insert(0, {str(PROJECT / 'src')!r})\n"
        "import FreeCAD\n"
        "runtime = [str(value) for value in FreeCAD.Version()]\n"
        f"if runtime[:2] != {VERSION!r}:\n"
        "    raise RuntimeError(f'Unexpected FreeCAD version: {runtime}')\n"
        f"imports = {IMPORTS!r}\n"
        "for name in imports:\n"
        "    importlib.import_module(name)\n"
        "print('FOUR_DRIVE_RACK_RUNTIME ' + json.dumps(runtime), flush=True)\n"
        f"action = {action!r}\n"
        f"run = runpy.run_path({str(PROJECT / 'src/main.py')!r})['run']\n"
        "try:\n"
        "    results = run(stage, action)\n"
        "except Exception:\n"
        "    import traceback\n"
        "    traceback.print_exc()\n"
        "    raise SystemExit(1)\n"
        "payload = dict(action=action, runtime=runtime, imports=imports, results=results)\n"
        "result = stage / 'console-result.json'\n"
        "result.write_text(json.dumps(payload, allow_nan=False), encoding='utf-8')\n"
        f"print({COMPLETION!r}, flush=True)\n",
        encoding="utf-8",
    )
    return entry


def terminate_group(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    kill_at = time.monotonic() + 10
    while time.monotonic() < kill_at:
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


def run_console(executable, stage, log, action, deadline, execution):
    entry = write_bootstrap(stage, action)
    command = [str(executable), "-c", str(entry)]
    private_env = {
        "APPIMAGE_EXTRACT_AND_RUN": "1",
        "FREECAD_QT_QPA_PLATFORM": "offscreen",
        "QT_QPA_PLATFORM": "offscreen",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    for key, name in (
        ("HOME", "home"), ("XDG_CONFIG_HOME", "config"),
        ("XDG_CACHE_HOME", "cache"), ("XDG_DATA_HOME", "data"),
    ):
        directory = stage / name
        directory.mkdir(mode=0o700)
        private_env[key] = str(directory)

    with tempfile.TemporaryDirectory(prefix="appimage-", dir=stage) as scratch:
        private_env["TMPDIR"] = scratch
        env = os.environ.copy()
        for key in ("PYTHONHOME", "PYTHONPATH", "PYTHONPYCACHEPREFIX"):
            env.pop(key, None)
        env.update(private_env)
        execution.update(command=command, cwd=str(PROJECT), environment=private_env, stdin="/dev/null")
        with (log / "stdout.log").open("wb") as stdout, (log / "stderr.log").open("wb") as stderr:
            remaining(deadline)
            process = subprocess.Popen(
                command, cwd=PROJECT, env=env, stdin=subprocess.DEVNULL,
                stdout=stdout, stderr=stderr, start_new_session=True,
            )
            try:
                process.wait(timeout=remaining(deadline))
            except (subprocess.TimeoutExpired, TimeoutError) as error:
                terminate_group(process)
                raise TimeoutError("FreeCAD console exceeded the command execution budget.") from error
            except KeyboardInterrupt:
                terminate_group(process)
                raise
            finally:
                execution["exit_status"] = process.returncode


def check_results(results, action):
    if not isinstance(results, dict):
        raise RuntimeError("The staged FreeCAD result lacks validation evidence.")
    for key in ("parameters", "criteria"):
        if not isinstance(results.get(key), dict) or not results[key]:
            raise RuntimeError(f"The staged FreeCAD result lacks {key} evidence.")
    if not isinstance(results.get("pending"), list):
        raise RuntimeError("The staged FreeCAD result lacks pending observations.")

    for name in publication.CASES[action]:
        case = results.get(name)
        if not isinstance(case, dict):
            raise RuntimeError(f"The staged FreeCAD result lacks the {name} case.")
        for key in ("outputs", "native", "print_poses", "step"):
            if not isinstance(case.get(key), dict) or not case[key]:
                raise RuntimeError(f"The staged FreeCAD result lacks {name} {key} evidence.")
        if case.get("guide_height_mm") != guide_height(name):
            raise RuntimeError(f"The staged FreeCAD result has the wrong guide height for {name}.")
        if case.get("before_save_matches_reopened") is not True:
            raise RuntimeError(f"The staged FreeCAD result lacks {name} save/reopen agreement.")

    if action == "validate":
        if results.get("repeat_matches") is not True:
            raise RuntimeError("The staged FreeCAD result lacks repeat-build agreement.")
        variation = results.get("guide45_comparison")
        if not isinstance(variation, dict) or not variation:
            raise RuntimeError("The staged FreeCAD result lacks the guide45 comparison.")


def read_completion(stage, log, action, execution):
    runtime_prefix = "FOUR_DRIVE_RACK_RUNTIME "
    version_record = None
    tracebacks = False
    for name in ("stdout.log", "stderr.log"):
        with (log / name).open(encoding="utf-8", errors="replace") as stream:
            for line in stream:
                clean = line.strip()
                tracebacks |= "Traceback (most recent call last):" in line
                if name == "stdout.log":
                    if clean.startswith(runtime_prefix):
                        version_record = json.loads(clean.removeprefix(runtime_prefix))
                        execution["runtime"]["version"] = version_record
                    if clean == COMPLETION:
                        execution["completion_marker"] = True

    if execution["exit_status"] != 0 or tracebacks or not execution["completion_marker"]:
        raise RuntimeError("FreeCAD failed or did not report structured completion.")

    result_file = stage / "console-result.json"
    if result_file.is_symlink() or not result_file.is_file():
        raise RuntimeError("FreeCAD did not produce the staged console result.")
    record = json.loads(result_file.read_text(encoding="utf-8"))
    if (
        not isinstance(record, dict)
        or record.get("action") != action
        or not isinstance(version_record, list)
        or version_record[:2] != VERSION
        or record.get("runtime") != version_record
        or record.get("imports") != list(IMPORTS)
    ):
        raise RuntimeError("The staged FreeCAD result has invalid action or runtime evidence.")

    results = record.get("results")
    check_results(results, action)
    execution["runtime"]["imports"] = record["imports"]
    return results


def run_locked(action, deadline, before):
    prefix = datetime.now(timezone.utc).strftime(f"{action}-%Y%m%dT%H%M%SZ-")
    stage = Path(tempfile.mkdtemp(prefix=prefix, dir=PROJECT / "staging"))
    log = PROJECT / "logs" / stage.name
    log.mkdir(mode=0o700)
    run_report = log / "run.json"
    execution = {
        "action": action,
        "launcher": sys.orig_argv,
        "run_id": stage.name,
        "staging": str(stage.relative_to(PROJECT)),
        "limit_seconds": BUDGET[action],
        "deadline_monotonic": deadline,
        "timed_out": False,
        "exit_status": None,
        "completion_marker": False,
        "logs": {name: str((log / f"{name}.log").relative_to(PROJECT)) for name in ("stdout", "stderr")},
        "run_report": str(run_report.relative_to(PROJECT)),
    }
    try:
        for name in ("stdout.log", "stderr.log"):
            (log / name).touch()
        executable = runtime_identity(stage, execution)
        run_console(executable, stage, log, action, deadline, execution)
        results = read_completion(stage, log, action, execution)
        remaining(deadline)
        write_json(run_report, {"status": "console_complete", "execution": execution})
        publication.finish(PROJECT, stage, before, action, results, execution)
    except (Exception, KeyboardInterrupt) as error:
        execution["timed_out"] = isinstance(error, TimeoutError)
        write_json(run_report, {"status": "failed", "error": str(error), "execution": execution})
        raise RuntimeError(f"{str(error) or type(error).__name__}. See {run_report}") from error

    report = PROJECT / "reports/validation.json" if action == "validate" else stage / "candidate.json"
    print(f"{action} complete. See {report}")


def interrupt(signum, _frame):
    raise KeyboardInterrupt(signal.Signals(signum).name)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in BUDGET:
        print("Usage: ./scripts/build.sh or ./scripts/validate.sh", file=sys.stderr)
        return 2
    action = sys.argv[1]
    if sys.version_info < (3, 11):
        print("The four-drive rack runner requires Python 3.11 or later.", file=sys.stderr)
        return 1
    deadline = time.monotonic() + BUDGET[action]
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    try:
        with publication.lock(PROJECT):
            before = publication.preflight(PROJECT)
            remaining(deadline)
            run_locked(action, deadline, before)
    except (Exception, KeyboardInterrupt) as error:
        print(str(error) or type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
