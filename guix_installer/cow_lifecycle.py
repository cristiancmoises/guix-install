"""Security Ops GUI integration with the live installer's protected COW lifecycle.

Copyright © 2026 Cristian Cezar Moisés
SPDX-License-Identifier: AGPL-3.0-or-later
"""
import contextlib
import fcntl
import os
import re
import stat
from pathlib import Path


def mount_tree_is_clear(snapshot: str, target: str) -> bool:
    """Reject any mounted target or descendant, and malformed mount snapshots."""
    if not target.startswith("/") or target == "/" or target.endswith("/"):
        return False
    saw_root = False
    rows = snapshot.splitlines()
    if not rows:
        return False
    for row in rows:
        fields = row.split()
        if (len(fields) < 10 or not fields[0].isdigit() or not fields[1].isdigit()
                or not re.fullmatch(r"\d+:\d+", fields[2])
                or "-" not in fields[6:]):
            return False
        separator = fields.index("-", 6)
        if len(fields) != separator + 4:
            return False
        mountpoint = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), fields[4])
        if not mountpoint.startswith("/"):
            return False
        if mountpoint == "/":
            saw_root = True
        if mountpoint == target or mountpoint.startswith(target + "/"):
            return False
    return saw_root


@contextlib.contextmanager
def private_lock(path: Path):
    """Acquire the same lock inode used by the TUI's flock supervisor."""
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_gid != 0
                or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1):
            raise ValueError("Unsafe installer lock metadata")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("Another installation is running") from exc
        # Confirm the locked descriptor still names the path we opened.
        current = path.lstat()
        if (current.st_dev, current.st_ino) != (info.st_dev, info.st_ino):
            raise ValueError("Installer lock was replaced")
        yield fd
    finally:
        os.close(fd)


class RecoveryRequired(ValueError):
    """The owned helper's termination has not been established."""


def run_owned(command, *, env=None):
    """Run only our direct child in its own session; relay termination safely.

    The Guile COW helper owns its journal and subordinate namespaces. Never
    kill it on a convenience timeout or signal an arbitrary existing process.
    """
    import signal
    import subprocess

    handled = (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGQUIT)
    previous = {}
    pending = []
    child = None

    def forward(sig, _frame):
        pending.append(sig)
        if child is None or child.returncode is not None:
            return
        try:
            if os.getpgid(child.pid) == child.pid:
                os.killpg(child.pid, sig)
        except ProcessLookupError:
            pass

    try:
        for sig in handled:
            previous[sig] = signal.signal(sig, forward)
        child = subprocess.Popen(
            command, env=env, start_new_session=True, close_fds=True, umask=0o077
        )
        for sig in pending[:]:
            try:
                if os.getpgid(child.pid) == child.pid:
                    os.killpg(child.pid, sig)
            except ProcessLookupError:
                pass
        result = child.wait()
        try:
            os.killpg(child.pid, 0)
        except ProcessLookupError:
            pass
        else:
            raise RecoveryRequired("Owned COW process group has not drained")
        if pending:
            raise ValueError("Installation interrupted; review the COW recovery state")
        return result
    except BaseException as exc:
        if child is not None and child.returncode is None:
            raise RecoveryRequired("Cannot establish COW helper termination") from exc
        raise
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


@contextlib.contextmanager
def held_inhibitor(command, *, env=None):
    """The trusted inhibitor executes its child only after acquisition."""
    import select
    import subprocess
    child = subprocess.Popen(command, env=env, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, start_new_session=True,
                             close_fds=True, umask=0o077)
    try:
        if (not select.select([child.stdout], [], [], 10)[0]
                or child.stdout.readline() != b"READY\n" or child.poll() is not None):
            raise ValueError("Cannot inhibit sleep during live installation")
        yield
    finally:
        child.stdin.close()
        child.stdout.close()
        try:
            child.wait(timeout=15)
        except subprocess.TimeoutExpired as exc:
            # The pipe EOF releases an ordinary inhibitor; a stuck process
            # requires investigation, not an indiscriminate kill.
            raise RecoveryRequired("Installation inhibitor did not terminate") from exc


def helper_argv(paths, lock, arguments):
    return [paths["flock"], "-n", "-E", "75", "--no-fork", str(lock),
            paths["guile"], "-L", paths["site"], "-C", paths["ccache"],
            "-s", paths["helper"], *arguments]


def _root_directory(path: Path, mode: int | tuple[int, ...]):
    allowed_modes = mode if isinstance(mode, tuple) else (mode,)
    info = path.lstat()
    if (path.resolve(strict=True) != path or not stat.S_ISDIR(info.st_mode)
            or info.st_uid != 0 or info.st_gid != 0
            or stat.S_IMODE(info.st_mode) not in allowed_modes):
        raise ValueError(f"Unsafe root-owned directory: {path}")


def _store_path(link: Path, kind: str):
    path = link.resolve(strict=True)
    info = path.lstat()
    if (not str(path).startswith("/gnu/store/") or info.st_uid != 0
            or info.st_gid != 0 or info.st_mode & 0o222):
        raise ValueError(f"Unsafe immutable store path: {link}")
    if kind == "directory":
        if not stat.S_ISDIR(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o555:
            raise ValueError(f"Unsafe store directory: {link}")
    elif (not stat.S_ISREG(info.st_mode)
          or (kind == "executable" and not info.st_mode & 0o111)):
        raise ValueError(f"Unsafe store file: {link}")
    return str(path)


def live_media_active():
    """Observe the live-only credential marker's metadata, never its content."""
    marker = Path("/run/securityops/live-console-credential")
    try:
        info = marker.lstat()
    except FileNotFoundError:
        return False
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_gid != 0
            or stat.S_IMODE(info.st_mode) != 0o400 or info.st_nlink != 1):
        raise ValueError("Unsafe live media marker")
    _root_directory(marker.parent, 0o700)
    return True


class LiveCowSession:
    """One serialized live-media installation, using the existing Guile helper."""
    runtime = Path("/run/securityops-installer")
    target = Path("/mnt")
    journal = runtime / "cow-system-init.state"
    unsafe = runtime / "gui-cow-unsafe"
    cow_lock = runtime / "cow-system-init.lock"

    def __init__(self, source, profile, urls):
        self.source = Path(source)
        self.profile = profile  # Keep exact profile argv[0], never canonicalize.
        self.urls = urls
        self.safe_to_unmount = True
        self.environment = None

    def prepare(self):
        if os.geteuid() != 0 or os.getegid() != 0 or not live_media_active():
            raise ValueError("COW installer requires the verified live root session")
        parent = self.runtime.parent
        info = parent.lstat()
        if (parent.resolve(strict=True) != parent or not stat.S_ISDIR(info.st_mode)
                or info.st_uid != 0 or info.st_gid != 0 or info.st_mode & 0o022):
            raise ValueError("Unsafe installer runtime parent")
        self.runtime.mkdir(mode=0o700, exist_ok=True)
        _root_directory(self.runtime, 0o700)
        if os.path.lexists(self.unsafe):
            raise RecoveryRequired("Previous GUI COW process is ambiguous; reboot live media")
        prefix = Path("/run/current-system/profile")
        links = {
            "flock": (prefix / "bin/flock", "executable"),
            "guile": (prefix / "bin/guile", "executable"),
            "bash": (prefix / "bin/bash", "executable"),
            "site": (prefix / "share/guile/site/3.0", "directory"),
            "ccache": (prefix / "lib/guile/3.0/site-ccache", "directory"),
            "extensions": (prefix / "lib/guile/3.0/extensions", "directory"),
            "cert": (prefix / "etc/ssl/certs/ca-certificates.crt", "file"),
            "certdir": (prefix / "etc/ssl/certs", "directory"),
            "helper": (self.source / "securityops/installer/cow-system-init.scm", "file"),
            "channels": (self.source / "channels.guix", "file"),
        }
        self.paths = {name: _store_path(path, kind) for name, (path, kind) in links.items()}
        inhibitor_descriptor = Path(_store_path(self.source.parent / "release-inhibitor", "file"))
        inhibitor = Path(inhibitor_descriptor.read_text().strip())
        if not str(inhibitor).startswith("/gnu/store/") or inhibitor.name != "elogind-inhibit":
            raise ValueError("Invalid packaged sleep inhibitor")
        self.paths["inhibitor"] = _store_path(inhibitor, "executable")

        if stat.S_IMODE(Path(self.paths["cert"]).stat().st_mode) != 0o444:
            raise ValueError("Unsafe release certificate mode")
        if stat.S_IMODE(Path(self.paths["channels"]).stat().st_mode) != 0o444:
            raise ValueError("Unsafe release channel lock mode")
        self.pid = str(os.getpid())
        self.start = Path("/proc/self/stat").read_text().rsplit(") ", 1)[1].split()[19]
        if not self.start.isdigit():
            raise ValueError("Cannot bind installer process identity")

    def require_empty_target(self):
        # The ISO9660 lower directory is root-owned 0555 until overlay copy-up.
        # Both modes forbid group/other writes; ownership, real path, mounts,
        # contents and the independent disk checks stay mandatory.
        _root_directory(self.target, (0o555, 0o755))
        if (not mount_tree_is_clear(Path("/proc/self/mountinfo").read_text(), str(self.target))
                or any(self.target.iterdir())):
            raise ValueError("Live installation mountpoint /mnt is occupied")

    @contextlib.contextmanager
    def staging(self):
        self.require_empty_target()
        yield self.target

    def _mark_ambiguous(self):
        self.safe_to_unmount = False
        try:
            fd = os.open(self.unsafe, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        except FileExistsError:
            return
        with os.fdopen(fd, "w") as stream:
            stream.write("COW process termination not established; reboot live media.\n")
            stream.flush()
            os.fsync(stream.fileno())

    def _run(self, arguments):
        self.safe_to_unmount = False
        try:
            status = run_owned(helper_argv(self.paths, self.cow_lock, arguments),
                               env=self.environment)
        except RecoveryRequired:
            self._mark_ambiguous()
            raise
        except BaseException:
            # run_owned only raises generic interruption after group exit.
            self.safe_to_unmount = not os.path.lexists(self.journal)
            raise
        self.safe_to_unmount = not os.path.lexists(self.journal)
        if status or not self.safe_to_unmount:
            raise ValueError(f"Protected COW helper exited {status}; review recovery state")

    def _private_environment(self):
        import secrets
        root = self.runtime / ("session." + secrets.token_hex(12))
        root.mkdir(mode=0o700)
        _root_directory(root, 0o700)
        names = {"HOME": "home", "XDG_CONFIG_HOME": "xdg-config",
                 "XDG_CACHE_HOME": "xdg-cache", "XDG_DATA_HOME": "xdg-data",
                 "XDG_STATE_HOME": "xdg-state", "XDG_RUNTIME_DIR": "xdg-runtime",
                 "TMPDIR": "tmp"}
        env = {"PATH": "/run/privileged/bin:/run/setuid-programs:/run/current-system/profile/bin:/run/current-system/profile/sbin",
               "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8",
               "GUILE_EXTENSIONS_PATH": self.paths["extensions"],
               "SSL_CERT_FILE": self.paths["cert"], "SSL_CERT_DIR": self.paths["certdir"],
               "GIT_SSL_CAINFO": self.paths["cert"]}
        for key, name in names.items():
            directory = root / name
            directory.mkdir(mode=0o700)
            _root_directory(directory, 0o700)
            env[key] = str(directory)
        self.private_root = root
        self.environment = env

    @contextlib.contextmanager
    def exclusive(self):
        self.prepare()
        with private_lock(self.runtime / "installer.lock"):
            # Establish the private lifecycle lock before the child takes it.
            with private_lock(self.cow_lock):
                pass
            self._private_environment()
            command = [self.paths["inhibitor"], "--what=sleep:idle", "--mode=block",
                       "--no-ask-password", "--who=Security Ops Installer",
                       "--why=Installing the operating system", "--",
                       self.paths["bash"], "--noprofile", "--norc", "-c",
                       "printf 'READY\\n'; IFS= read -r _ || :"]
            with held_inhibitor(command, env=self.environment):
                self._run(["--recover-only", self.pid, self.start, self.paths["flock"]])
                self.require_empty_target()
                yield self

    def initialize(self, config: Path, target: Path, staged_source: Path):
        import secrets
        if (target != self.target or config != self.target / "etc/config.scm"
                or staged_source != self.target / "etc/securityops/src"):
            raise ValueError("Unexpected protected installation path")
        if os.path.lexists(self.journal):
            raise RecoveryRequired("Unrecovered COW journal")
        _root_directory(staged_source, 0o755)
        # The adapter has copied only regular immutable release files into
        # the exact mounted target; freeze the top-level provider directory.
        staged_source.chmod(0o555)
        backup = self.runtime / ("guix-db." + secrets.token_hex(12))
        fd = os.open(backup, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
        os.close(fd)
        self._run([str(target), str(config), self.paths["channels"], str(staged_source),
                   self.urls, str(backup), self.paths["cert"], self.paths["certdir"],
                   str(self.private_root), self.pid, self.start, self.paths["flock"], self.profile])
        if os.path.lexists(backup):
            self.safe_to_unmount = False
            raise RecoveryRequired("COW database backup still exists after successful init")

    def require_safe_cleanup(self):
        if not self.safe_to_unmount or os.path.lexists(self.journal) or os.path.lexists(self.unsafe):
            raise RecoveryRequired("COW recovery is incomplete; installed mounts preserved")
