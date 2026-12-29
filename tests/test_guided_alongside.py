import unittest
from unittest.mock import patch, Mock
from guix_installer import gui, core
class Alongside(unittest.TestCase):
    def test_absolute_guided_command_preserves_windows_mode(self):
        with patch.object(core, "_securityops_adapter_ready", True, create=True), \
             patch.object(gui.os.path, "isfile", return_value=True), \
             patch.object(gui.os, "access", return_value=True), \
             patch.object(gui.shutil, "which", side_effect=lambda x: "/fixed/konsole" if x=="konsole" else None), \
             patch.dict(gui.os.environ, {"XDG_CURRENT_DESKTOP":"KDE"}):
            self.assertEqual(gui.guided_alongside_command("en"), [
                "/fixed/konsole", "-e", "/run/current-system/profile/bin/security-ops-install", "--alongside-only"])
    def test_refuses_non_release(self):
        with patch.object(core, "_securityops_adapter_ready", False, create=True):
            with self.assertRaises(core.InstallError):
                gui.guided_alongside_command("en")
    def test_refuses_missing_installer(self):
        with patch.object(core, "_securityops_adapter_ready", True, create=True), \
             patch.object(gui.os.path, "isfile", return_value=False):
            with self.assertRaises(core.InstallError):
                gui.guided_alongside_command("pt-BR")
    def test_no_duplicate_terminal(self):
        dummy=Mock()
        dummy.child.poll.return_value=None
        with patch.object(gui.subprocess,"Popen") as pop:
            gui.InstallerWindow.start_alongside(dummy)
            gui.InstallerWindow.start(dummy)
            pop.assert_not_called()
            self.assertEqual(dummy.error.call_count,2)
if __name__=="__main__": unittest.main()
