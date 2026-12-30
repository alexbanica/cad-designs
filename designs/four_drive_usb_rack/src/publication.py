"""Preserve local FreeCAD documents and install one matched, validated output set."""

from contextlib import contextmanager
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time

from parameters import BODIES


MODEL = "models/FourDriveRack.FCStd"
REPORT = "reports/validation.json"
OUTPUTS = {MODEL, "exports/FourDriveRack.step", *(f"exports/{body}.stl" for body in BODIES)}
PREDECESSOR_OUTPUTS = OUTPUTS | {"exports/ClipLeft.stl", "exports/ClipRight.stl"}
SLOTS = ("models", "exports", REPORT)
JOURNAL = ".publication-pending.json"
CASES = {"build": ("baseline",), "validate": ("baseline", "repeat", "guide45")}


def exists(path):
    return path.exists() or path.is_symlink()


def directory(path, create=False):
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise RuntimeError(f"Expected a local directory at {path}")
    if create:
        path.mkdir(exist_ok=True)
    return path


@contextmanager
def lock(project):
    directory(project)
    staging = directory(project / "staging", create=True)
    directory(project / "logs", create=True)
    fd = os.open(staging / ".runner.lock",
                 os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise RuntimeError("The project lock must be a regular file")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another FreeCAD command holds the project lock") from error
        yield
    finally:
        os.close(fd)


def file_hash(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or not before.st_size:
            raise RuntimeError(f"Expected a nonempty regular file at {path}")
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        after = path.stat(follow_symlinks=False)
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns
        ):
            raise RuntimeError(f"File changed while being read: {path}")
        return digest


def inventory(path, slot):
    if not exists(path):
        return None
    if slot == REPORT:
        return file_hash(path)
    return {f"{slot}/{item.name}": file_hash(item) for item in sorted(directory(path).iterdir())}


def read_record(path):
    before = file_hash(path)
    contents = path.read_bytes()
    if hashlib.sha256(contents).hexdigest() != before:
        raise RuntimeError(f"Record changed while being read: {path}")
    return json.loads(contents)


def write_record(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def sync_directory(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def move(source, target):
    """Use Linux no-replace rename so a racing save is preserved."""
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    if rename(-100, os.fsencode(source), -100, os.fsencode(target), 1):
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), target)
    sync_directory(source.parent)
    if target.parent != source.parent:
        sync_directory(target.parent)


def clear_journal(stage):
    (stage / JOURNAL).unlink()


def output_snapshot(project):
    """Verify the installed set, including a complete validated predecessor."""
    directory(project / "reports")
    slots = {name: inventory(project / name, name) for name in SLOTS}
    outputs = {**(slots["models"] or {}), **(slots["exports"] or {})}
    if outputs or slots[REPORT]:
        record = read_record(project / REPORT)
        if (record.get("status") != "validated"
                or outputs.keys() not in (OUTPUTS, PREDECESSOR_OUTPUTS)
                or record.get("outputs") != outputs
                or file_hash(project / REPORT) != slots[REPORT]):
            raise RuntimeError("Installed hashes or inventory differ from the last validated report")
    return slots


def source_snapshot(project):
    sources = {}
    for folder in ("src", "scripts"):
        for current, dirs, files in os.walk(directory(project / folder), onerror=raise_scan_error):
            dirs[:] = sorted(name for name in dirs if name != "__pycache__")
            for name in dirs:
                directory(Path(current) / name)
            for name in sorted(files):
                if not name.endswith(".pyc"):
                    path = Path(current) / name
                    sources[path.relative_to(project).as_posix()] = file_hash(path)
    revision = subprocess.run(
        ["git", "--no-optional-locks", "rev-parse", "HEAD"], cwd=project,
        capture_output=True, text=True, timeout=5, check=False,
    )
    return {"revision": revision.stdout.strip() if revision.returncode == 0 else None,
            "sha256": sources}


def raise_scan_error(error):
    raise error


def check_native_paths(project):
    for current, dirs, files in os.walk(project, onerror=raise_scan_error):
        folder = Path(current)
        if folder == project and "staging" in dirs:
            dirs.remove("staging")
        for name in (*dirs, *files):
            path = (folder / name).relative_to(project).as_posix()
            if name.lower().endswith(".fcstd") and path != MODEL:
                raise RuntimeError(f"Unexpected native document at {path}")


def transaction_paths(project, stage):
    baseline = directory(stage / "baseline")
    backup = directory(stage / "previous")
    directory(project / "reports")
    return {
        slot: (baseline / slot, project / slot, backup / slot) if slot != REPORT else
        (stage / "validation.json", project / REPORT, backup / "validation.json")
        for slot in SLOTS
    }


def restore(project, stage):
    """Recover a known interruption or stop with all conflicting bytes retained."""
    journal = read_record(stage / JOURNAL)
    old, new = journal["old"], journal["new"]
    paths = transaction_paths(project, stage)
    remove, restore_old = {}, {}
    for slot, (candidate, destination, backup) in paths.items():
        staged, installed, saved = (inventory(path, slot) for path in paths[slot])
        if staged is None and installed == new[slot]:
            remove[slot] = (destination, candidate, new[slot])
            installed = None
        elif staged != new[slot]:
            raise RuntimeError(f"Changed candidate at {candidate} or {destination}")
        if saved is not None and saved == old[slot] and installed is None:
            restore_old[slot] = (backup, destination, old[slot])
        elif saved is not None or installed != old[slot]:
            raise RuntimeError(f"Changed installed or backed-up contents at {destination} or {backup}")

    for operation, order in ((remove, (REPORT, "exports", "models")),
                             (restore_old, SLOTS)):
        for slot in order:
            if slot in operation:
                source, target, expected = operation[slot]
                if inventory(source, slot) != expected:
                    raise RuntimeError(f"Recovery input changed at {source}")
                move(source, target)
    if output_snapshot(project) != old:
        raise RuntimeError("Prior output set changed during recovery")
    clear_journal(stage)


def preflight(project):
    """Run under the project lock before probing or starting FreeCAD."""
    staging = directory(project / "staging")
    pending = []
    for run in staging.iterdir():
        if run.is_dir():
            directory(run)
            if exists(run / JOURNAL):
                pending.append(run)
    if len(pending) > 1:
        raise RuntimeError(f"Multiple interrupted publications in {staging}. Preserve them for inspection.")
    if pending:
        try:
            restore(project, pending[0])
        except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
            raise RuntimeError(f"Interrupted publication at {pending[0]} needs inspection: {error}") from error
    try:
        check_native_paths(project)
        installed = output_snapshot(project)
    except (OSError, ValueError, AttributeError, RuntimeError) as error:
        raise RuntimeError(
            f"Cannot establish native document provenance. Preserve the files and decide whether "
            f"to keep the edits before proceeding. {error}"
        ) from error
    return {"installed": installed, "source": source_snapshot(project)}


def remaining(execution):
    deadline = execution.get("deadline_monotonic")
    if deadline is not None and time.monotonic() >= deadline:
        raise TimeoutError("The FreeCAD command exhausted its execution budget")


def verify_cases(stage, action, results):
    for case in CASES[action]:
        root = directory(stage / case)
        if {path.name for path in root.iterdir()} != {"models", "exports"}:
            raise RuntimeError(f"Incomplete or unexpected output directories for {case}")
        actual = {**(inventory(root / "models", "models") or {}),
                  **(inventory(root / "exports", "exports") or {})}
        if actual.keys() != OUTPUTS or actual != results[case]["outputs"]:
            raise RuntimeError(f"Incomplete, unexpected or changed outputs for {case}")


def publish(project, stage, before, report, execution):
    directory(project / "reports", create=True)
    (stage / "previous").mkdir()
    staged_report = stage / "validation.json"
    write_record(staged_report, report)
    paths = transaction_paths(project, stage)
    old = before["installed"]
    new = {slot: inventory(paths[slot][0], slot) for slot in SLOTS}
    outputs = {**(new["models"] or {}), **(new["exports"] or {})}
    if outputs.keys() != OUTPUTS or outputs != report["outputs"]:
        raise RuntimeError("The baseline changed before publication")
    if preflight(project) != before:
        raise RuntimeError("Published files or project source changed before publication")
    remaining(execution)
    journal_temp = stage / ".publication-prepared.json"
    write_record(journal_temp, {"old": old, "new": new})
    try:
        move(journal_temp, stage / JOURNAL)
        for slot in (REPORT, "models", "exports"):
            remaining(execution)
            _, destination, backup = paths[slot]
            if inventory(destination, slot) != old[slot]:
                raise RuntimeError(f"Prior contents changed at {destination}")
            if old[slot] is not None:
                move(destination, backup)
                if inventory(backup, slot) != old[slot]:
                    raise RuntimeError(f"Prior contents changed at {backup}")
        for slot in SLOTS:
            remaining(execution)
            candidate, destination, _ = paths[slot]
            move(candidate, destination)
        if (output_snapshot(project) != new or source_snapshot(project) != before["source"]
                or any(inventory(paths[slot][2], slot) != old[slot] for slot in SLOTS)):
            raise RuntimeError("Installed outputs, backed-up files or source changed during publication")
        check_native_paths(project)
        remaining(execution)
        clear_journal(stage)
    except BaseException as error:
        if exists(stage / JOURNAL):
            try:
                restore(project, stage)
            except Exception as recovery_error:
                raise RuntimeError(
                    f"Publication failed ({error}). Preserve recovery data at {stage}. "
                    f"Automatic recovery stopped ({recovery_error})."
                ) from error
        raise


def finish(project, stage, before, action, results, execution):
    """Verify staged outputs and publish only a completed validation run."""
    if stage.parent != project / "staging":
        raise RuntimeError(f"Expected a direct project-local staging directory, got {stage}")
    directory(stage)
    remaining(execution)
    verify_cases(stage, action, results)
    if preflight(project) != before:
        raise RuntimeError("Installed outputs or project source changed during FreeCAD execution")
    case = CASES[action][0]
    report = {
        "status": "validated" if action == "validate" else "staged",
        "source": before["source"],
        "execution": execution,
        "staging": stage.relative_to(project).as_posix(),
        "results": results,
        "outputs": results[case]["outputs"],
        "print_quantities": {f"exports/{body}.stl": 1 for body in BODIES},
    }
    if action == "validate":
        report["previous_outputs"] = {
            "hashes": before["installed"],
            "backup": (stage / "previous").relative_to(project).as_posix(),
        }
        publish(project, stage, before, report, execution)
    else:
        write_record(stage / "candidate.json", report)
        remaining(execution)
    return report
