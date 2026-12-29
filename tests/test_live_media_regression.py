import os
import stat
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from guix_installer import core
from guix_installer.gui import terminal_command
from guix_installer.__main__ import elevate

class LiveMediaRegression(unittest.TestCase):
    def test_readonly_optical_boot_media_is_protected(self):
        with patch.object(core, "run", return_value="/dev/sr0 rom 1"):
            self.assertEqual(core.backing_disks("/dev/sr0"), {"/dev/sr0"})
    def test_writable_optical_unknown_and_malformed_fail_closed(self):
        for rows in ["/dev/sr0 rom 0", "/dev/loop0 loop 1", "/dev/sr0 rom",
                     "/dev/sr0 rom unknown", "sr0 rom 1"]:
            with self.subTest(rows=rows), patch.object(core, "run", return_value=rows):
                with self.assertRaises(core.InstallError):
                    core.backing_disks("/dev/sr0")
    def test_disk_ancestry_still_protected(self):
        with patch.object(core, "run", return_value="/dev/vda1 part 0\n/dev/vda disk 0"):
            self.assertEqual(core.backing_disks("/dev/vda1"), {"/dev/vda"})
    def test_optical_never_eligible_as_target(self):
        with self.assertRaises(core.InstallError):
            core.validate_disk({"type":"rom", "size":64*1024**3, "ro":True}, set(), set(), set())
    def test_kde_prefers_konsole_to_xterm(self):
        commands={"xterm":"/usr/bin/xterm", "konsole":"/usr/bin/konsole"}
        with patch.dict(os.environ, {"XDG_CURRENT_DESKTOP":"KDE","WAYLAND_DISPLAY":"wayland-0"}), patch("shutil.which", side_effect=commands.get):
            self.assertEqual(terminal_command(core.Options(), "pt-BR")[:2], ["/usr/bin/konsole","-e"])
    def test_guix_root_owned_setuid_sudo_preferred(self):
        metadata = SimpleNamespace(st_uid=0,st_mode=stat.S_IFREG|0o4755)
        with patch("os.geteuid",return_value=1000), patch("os.stat",return_value=metadata), patch("os.access",return_value=True), patch("shutil.which",return_value="/run/current-system/profile/bin/sudo"), patch("os.execv") as execute:
            elevate(core.Options(),"pt-BR","dark",True)
        self.assertEqual(execute.call_args.args[0],"/run/setuid-programs/sudo")
    def test_untrusted_guix_sudo_not_selected(self):
        metadata = SimpleNamespace(st_uid=1000,st_mode=stat.S_IFREG|0o4755)
        with patch("os.geteuid",return_value=1000), patch("os.stat",return_value=metadata), patch("os.access",return_value=True), patch("shutil.which",return_value="/usr/bin/sudo"), patch("os.execv") as execute:
            elevate(core.Options(),"pt-BR","dark",True)
        self.assertEqual(execute.call_args.args[0],"/usr/bin/sudo")
