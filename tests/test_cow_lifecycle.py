"""Bounded tests for GUI/TUI shared lifecycle, no actual mounts or disk writes."""
import os
import stat
import signal
import sys
import threading
import time
import tempfile
import unittest
from pathlib import Path
import importlib

try:
    from guix_installer import cow_lifecycle as cow
except ImportError:
    try:
        import cow_lifecycle as cow
    except ImportError:
        cow = None


class CowLifecycleTests(unittest.TestCase):
    def require_module(self):
        self.assertIsNotNone(cow, "GUI COW lifecycle not implemented")

    def test_no_mount_at_or_below_staging_root(self):
        self.require_module()
        root = "10 1 0:1 / / rw - overlay overlay rw\n"
        self.assertTrue(cow.mount_tree_is_clear(root, "/mnt"))
        self.assertTrue(cow.mount_tree_is_clear(root + "11 10 8:1 / /mnt2 rw - ext4 /dev/sda rw\n", "/mnt"))
        for path in ("/mnt", "/mnt/boot/efi", "/mnt/foo\\040bar"):
            self.assertFalse(cow.mount_tree_is_clear(root + f"11 10 8:1 / {path} rw - ext4 /dev/sda rw\n", "/mnt"))

    def test_invalid_mount_snapshot_fail_closed(self):
        self.require_module()
        for value in ("", "invalid", "10 1 0:1 / / rw", "10 1 0:1 / / rw - overlay overlay rw\ntruncated"):
            self.assertFalse(cow.mount_tree_is_clear(value, "/mnt"))

    @unittest.skipUnless(os.geteuid() == 0, "requires isolated root test")
    def test_peer_lock_refuses_concurrent_installer(self):
        self.require_module()
        self.assertEqual(os.geteuid(), 0, "run this test as root in isolated CT only")
        directory = Path(tempfile.mkdtemp(prefix="cow-lifecycle-lock-test."))
        lock = directory / "installer.lock"
        with cow.private_lock(lock):
            self.assertEqual(stat.S_IMODE(lock.stat().st_mode), 0o600)
            with self.assertRaises(ValueError):
                with cow.private_lock(lock):
                    self.fail("second installer admitted")
        with cow.private_lock(lock):
            self.assertTrue(lock.is_file())

    @unittest.skipUnless(os.geteuid() == 0, "requires isolated root test")
    def test_unsafe_lock_entries_refused(self):
        self.require_module()
        directory = Path(tempfile.mkdtemp(prefix="cow-lifecycle-unsafe-test."))
        original = directory / "original"
        original.write_text("preserve")
        link = directory / "lock"
        link.symlink_to(original)
        with self.assertRaises((OSError, ValueError)):
            with cow.private_lock(link):
                self.fail("symlink accepted")
        self.assertEqual(original.read_text(), "preserve")
        unsafe = directory / "unsafe"
        unsafe.touch(mode=0o644)
        with self.assertRaises(ValueError):
            with cow.private_lock(unsafe):
                self.fail("public lock admitted")
        hard = directory / "hard"
        os.link(unsafe, hard)
        unsafe.chmod(0o600)
        with self.assertRaises(ValueError):
            with cow.private_lock(hard):
                self.fail("hardlinked lock admitted")

    def test_helper_command_keeps_exact_profile_and_lifecycle_lock(self):
        self.require_module()
        self.assertTrue(hasattr(cow, "helper_argv"))
        paths = dict(flock="/gnu/store/flock", guile="/gnu/store/guile",
                     site="/gnu/store/site", ccache="/gnu/store/ccache",
                     helper="/gnu/store/cow-system-init.scm")
        command = cow.helper_argv(paths, "/run/securityops-installer/cow-system-init.lock",
                                  ["--recover-only", "123", "456", paths["flock"]])
        self.assertEqual(command, [paths["flock"], "-n", "-E", "75", "--no-fork",
                                  "/run/securityops-installer/cow-system-init.lock",
                                  paths["guile"], "-L", paths["site"], "-C", paths["ccache"],
                                  "-s", paths["helper"], "--recover-only", "123", "456", paths["flock"]])
        profile = "/gnu/store/example-profile/bin/guix"
        command = cow.helper_argv(paths, "/run/securityops-installer/cow-system-init.lock",
                                  ["/mnt", "/mnt/etc/config.scm", "/gnu/store/channels.guix",
                                   "/mnt/etc/securityops/src", "https://example.invalid",
                                   "/run/securityops-installer/guix-db.abcdef",
                                   "/gnu/store/ca.pem", "/gnu/store/certs",
                                   "/run/securityops-installer/session.abcdef",
                                   "123", "456", paths["flock"], profile])
        self.assertEqual(command[-1], profile)
        self.assertNotIn("--disable-authentication", command)

    def test_inhibitor_lifetime_is_bound_to_installation_scope(self):
        self.require_module()
        self.assertTrue(hasattr(cow, "held_inhibitor"))
        directory = Path(tempfile.mkdtemp(prefix="cow-inhibitor-test."))
        released = directory / "released"
        code = "import sys; from pathlib import Path; print('READY', flush=True); sys.stdin.read(); Path(sys.argv[1]).write_text('released')"
        with cow.held_inhibitor([sys.executable, "-c", code, str(released)]):
            self.assertFalse(released.exists())
        self.assertEqual(released.read_text(), "released")
        with self.assertRaises(ValueError):
            with cow.held_inhibitor([sys.executable, "-c", "raise SystemExit(1)"]):
                self.fail("failed inhibitor admitted")

    def test_owned_group_success_and_failure(self):
        self.require_module()
        self.assertEqual(cow.run_owned([sys.executable, "-c", "pass"]), 0)
        self.assertEqual(cow.run_owned([sys.executable, "-c", "raise SystemExit(7)"]), 7)

    def test_owned_group_forwards_signal_and_waits(self):
        self.require_module()
        self.assertTrue(hasattr(cow, "run_owned"))
        directory = Path(tempfile.mkdtemp(prefix="cow-lifecycle-signal-test."))
        ready = directory / "ready"
        finished = directory / "finished"
        code = """
import signal, sys, time
from pathlib import Path
def stop(sig, frame):
    Path(sys.argv[2]).write_text(str(sig))
    raise SystemExit(0)
signal.signal(signal.SIGTERM, stop)
Path(sys.argv[1]).write_text("ready")
time.sleep(10)
raise SystemExit(9)
"""
        def signal_when_ready():
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline and not ready.exists():
                time.sleep(0.01)
            if ready.exists():
                os.kill(os.getpid(), signal.SIGTERM)
        sender = threading.Thread(target=signal_when_ready)
        sender.start()
        try:
            with self.assertRaisesRegex(ValueError, "interrupted"):
                cow.run_owned([sys.executable, "-c", code, str(ready), str(finished)])
        finally:
            sender.join()
        self.assertEqual(finished.read_text(), str(signal.SIGTERM))


if __name__ == "__main__":
    unittest.main()
