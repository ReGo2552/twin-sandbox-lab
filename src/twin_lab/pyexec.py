from __future__ import annotations

import json
import os
import runpy
import subprocess
import sys
import sysconfig
from dataclasses import dataclass
from pathlib import Path

MAX_EXEC_OUTPUT_BYTES = 8_192

BLOCKED_IMPORTS = frozenset(
    {
        "socket",
        "ssl",
        "http",
        "urllib",
        "ftplib",
        "smtplib",
        "poplib",
        "imaplib",
        "telnetlib",
        "webbrowser",
        "subprocess",
        "ctypes",
        "winreg",
        "multiprocessing",
        "concurrent",
        "asyncio",
        "pty",
        "fcntl",
        "resource",
        "signal",
    }
)

BLOCKED_EVENT_PREFIXES = (
    "socket.",
    "urllib.",
    "http.",
    "ftplib.",
    "smtplib.",
    "poplib.",
    "imaplib.",
    "telnetlib.",
    "ssl.",
    "webbrowser.",
    "subprocess.",
    "ctypes.",
    "winreg.",
    "msvcrt.",
)

BLOCKED_EVENTS = frozenset(
    {
        "os.system",
        "os.popen",
        "os.spawn",
        "os.exec",
        "os.fork",
        "os.posix_spawn",
        "os.startfile",
        "os.kill",
        "os.killpg",
        "os.putenv",
        "os.unsetenv",
    }
)

WRITE_PATH_EVENTS = frozenset(
    {
        "os.remove",
        "os.unlink",
        "os.rename",
        "os.replace",
        "os.mkdir",
        "os.makedirs",
        "os.rmdir",
        "os.chmod",
        "os.truncate",
        "shutil.rmtree",
        "shutil.move",
        "shutil.copyfile",
    }
)

READ_DIR_EVENTS = frozenset({"os.listdir", "os.scandir", "glob.glob"})


@dataclass
class PyExecResult:
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool


def _is_within(path: Path, root: Path) -> bool:
    try:
        return path.resolve().is_relative_to(root)
    except OSError:
        return False


def _install_audit_guard(workspace_root: Path, readonly_paths: list[Path]) -> None:
    ws_root = workspace_root.resolve()
    ro_roots = [p.resolve() for p in readonly_paths]
    allowed_read_roots: list[Path] = []
    for candidate in (
        Path(sys.base_prefix),
        Path(sys.prefix),
        Path(sysconfig.get_path("stdlib") or ""),
        Path(sys.executable).resolve().parent,
    ):
        try:
            resolved = candidate.resolve()
            if resolved.exists() and resolved not in allowed_read_roots:
                allowed_read_roots.append(resolved)
        except OSError:
            pass

    def _is_readonly_target(target: Path) -> bool:
        return any(_is_within(target, ro) for ro in ro_roots)

    def _is_allowed_read_path(target: Path) -> bool:
        if _is_within(target, ws_root):
            return True
        return any(_is_within(target, root) for root in allowed_read_roots)

    def _extract_paths(args: tuple[object, ...]) -> list[Path]:
        found: list[Path] = []
        for item in args:
            if isinstance(item, (str, bytes, os.PathLike)):
                try:
                    raw = os.fsdecode(item)
                except (TypeError, ValueError):
                    continue
                if raw:
                    found.append(Path(raw))
        return found

    def _guard(event: str, args: tuple[object, ...]) -> None:
        if event in BLOCKED_EVENTS or any(event.startswith(p) for p in BLOCKED_EVENT_PREFIXES):
            raise PermissionError(f"sandbox blocked operation: {event}")

        if event == "import" and args:
            mod_name = str(args[0] or "").split(".", 1)[0]
            if mod_name in BLOCKED_IMPORTS:
                raise PermissionError(f"sandbox blocked import: {mod_name}")
            return

        if event == "open" and len(args) >= 2:
            raw_path, mode = args[0], args[1]
            flags = args[2] if len(args) >= 3 else 0
            if isinstance(raw_path, int):
                if raw_path not in (0, 1, 2):
                    raise PermissionError("sandbox blocked raw file descriptor open")
                return
            try:
                target = Path(os.fsdecode(raw_path)).resolve()
            except (TypeError, ValueError, OSError) as exc:
                raise PermissionError(f"sandbox blocked invalid path: {exc}") from exc

            mode_str = str(mode or "r")
            write_flags = getattr(os, "O_WRONLY", 1) | getattr(os, "O_RDWR", 2) | getattr(os, "O_CREAT", 0) | getattr(os, "O_TRUNC", 0) | getattr(os, "O_APPEND", 0)
            is_write = any(ch in mode_str for ch in ("w", "a", "x", "+")) or (isinstance(flags, int) and bool(flags & write_flags))

            if is_write:
                if not _is_within(target, ws_root):
                    raise PermissionError(f"sandbox blocked write outside workspace: {target}")
                if _is_readonly_target(target):
                    raise PermissionError(f"sandbox blocked write to read-only path: {target.name}")
            else:
                if not _is_allowed_read_path(target):
                    raise PermissionError(f"sandbox blocked read outside workspace: {target}")
            return

        if event in WRITE_PATH_EVENTS:
            for p in _extract_paths(args):
                target = p.resolve()
                if not _is_within(target, ws_root):
                    raise PermissionError(f"sandbox blocked {event} outside workspace")
                if _is_readonly_target(target):
                    raise PermissionError(f"sandbox blocked {event} on read-only path: {target.name}")
            return

        if event in READ_DIR_EVENTS:
            for p in _extract_paths(args):
                target = p.resolve()
                if not _is_allowed_read_path(target):
                    raise PermissionError(f"sandbox blocked {event} outside workspace")
            return

    sys.addaudithook(_guard)


def run_sandboxed_python(
    workspace_root: Path,
    script_path: Path,
    script_args: list[str] | None = None,
    *,
    readonly_paths: list[Path] | None = None,
    timeout_s: float = 5.0,
) -> PyExecResult:
    ws_root = workspace_root.resolve()
    target = script_path.resolve()
    if not target.is_relative_to(ws_root):
        raise PermissionError("script path escapes workspace")

    ro_payload = json.dumps([str(p.resolve()) for p in (readonly_paths or [])])
    cmd = [
        sys.executable,
        "-I",
        "-X",
        "utf8",
        str(Path(__file__).resolve()),
        str(ws_root),
        str(target),
        ro_payload,
        *(script_args or []),
    ]
    env = {
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
    }
    for key in ("SYSTEMROOT", "WINDIR", "COMSPEC", "PATH", "TEMP", "TMP"):
        if key in os.environ:
            env[key] = os.environ[key]

    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ws_root),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
        )
        stdout = proc.stdout[:MAX_EXEC_OUTPUT_BYTES]
        stderr = proc.stderr[:MAX_EXEC_OUTPUT_BYTES]
        if len(proc.stdout) > MAX_EXEC_OUTPUT_BYTES:
            stdout += "\n[stdout truncated]"
        if len(proc.stderr) > MAX_EXEC_OUTPUT_BYTES:
            stderr += "\n[stderr truncated]"
        return PyExecResult(proc.returncode, stdout, stderr, False)
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or "") if isinstance(exc.stdout, str) else (exc.stdout or b"").decode("utf-8", errors="replace")
        err = (exc.stderr or "") if isinstance(exc.stderr, str) else (exc.stderr or b"").decode("utf-8", errors="replace")
        return PyExecResult(-1, out[:MAX_EXEC_OUTPUT_BYTES], (err[:MAX_EXEC_OUTPUT_BYTES] + "\n[execution timed out]").strip(), True)


def _child_main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) < 4:
        sys.stderr.write("pyexec: invalid arguments\n")
        sys.exit(2)
    ws_root = Path(sys.argv[1]).resolve()
    script_path = Path(sys.argv[2]).resolve()
    ro_paths = [Path(p) for p in json.loads(sys.argv[3])]
    script_args = sys.argv[4:]

    if not script_path.is_relative_to(ws_root):
        sys.stderr.write("pyexec: script escapes workspace\n")
        sys.exit(2)

    os.chdir(ws_root)
    sys.path.insert(0, str(ws_root))
    sys.argv = [str(script_path), *script_args]
    # Evict parent-loaded restricted modules so child imports hit the audit hook.
    for mod in list(sys.modules):
        top = mod.split(".", 1)[0]
        if top in BLOCKED_IMPORTS:
            sys.modules.pop(mod, None)
    _install_audit_guard(ws_root, ro_paths)
    runpy.run_path(str(script_path), run_name="__main__")


if __name__ == "__main__":
    _child_main()
