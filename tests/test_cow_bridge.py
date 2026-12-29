"""Integration of the GUI adapter and COW lifecycle (no real disks)."""
import contextlib
import json
from pathlib import Path
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

from guix_installer import core, cow_lifecycle, securityops_os


class BridgeTests(unittest.TestCase):
    def setup_adapter(self, mismatch=False):
        root = Path(tempfile.mkdtemp(prefix="gui-cow-bridge."))
        source = root / "securityops-source"
        (source / "securityops").mkdir(parents=True)
        version = "7.4"
        digest = core.kernels.BUNDLED_SHA256.get(version, "a" * 64)
        (source / "securityops/settings.json").write_text(json.dumps({"kernel": {"version": version, "sha256": digest}}))
        lock = "(list (channel (name 'guix)))\n"
        (source / "channels.guix").write_text(lock)
        profile = "/gnu/store/cln21askrnf1yci82lv4bgmzm2lvy65b-profile/bin/guix"
        (root / "release-guix-profile").write_text(profile + "\n")
        config = root / "configuration.scm"
        config.write_text(securityops_os.KERNEL_MARKER)
        fake = types.SimpleNamespace(**vars(core))
        fake.validate_options = Mock()
        fake.run = Mock(return_value="(list)" if mismatch else lock.strip())
        fake.unmount_owned = Mock()
        fake.staging_directory = Mock(return_value=contextlib.nullcontext(root))
        fake.install_system = Mock()
        original_install = fake.install_system
        original_unmount = fake.unmount_owned
        securityops_os.activate(fake, root)
        options = core.Options(mode="system", desktop="kde", kernel="securityops",
                               kernel_version=version, disk="/dev/vda",
                               channels=core.channels_catalog.OPTIONAL_NAMES)
        session = Mock()
        session.exclusive.return_value = contextlib.nullcontext(session)
        session.staging.return_value = contextlib.nullcontext(Path("/mnt"))
        provider = Path("/mnt/etc/securityops/src")
        return fake, options, source, profile, config, lock, session, provider, original_install, original_unmount

    def test_live_install_routes_exact_init_through_cow_and_preserves_cleanup_guard(self):
        fake, options, source, profile, config, lock, session, provider, original_function, _ = self.setup_adapter()
        called = []
        # Exercise the captured original core at its real adapter boundaries.
        def install(*args):
            with fake.staging_directory() as target:
                self.assertEqual(target, Path("/mnt"))
                fake.run(["guix", "time-machine", "-C", str(source / "channels.guix"),
                          "--", "system", "init", str(config), str(target), "--fallback"])
                fake.unmount_owned(target, "8:1", ("17", "/"))
                called.append("done")
        original_function.side_effect = install
        with (patch.object(cow_lifecycle, "live_media_active", return_value=True),
              patch.object(cow_lifecycle, "LiveCowSession", return_value=session),
              patch.object(securityops_os, "_trusted_release_executable", return_value=profile),
              patch.object(securityops_os, "_stage_provider", return_value=provider)):
            fake.install_system(options, "ERASE /dev/vda", "unused", None)
        self.assertEqual(called, ["done"])
        session.initialize.assert_called_once_with(config, Path("/mnt"), provider)
        session.require_safe_cleanup.assert_called_once()

    def test_incomplete_cow_recovery_prevents_unmount(self):
        fake, options, source, profile, config, lock, session, provider, original, unmount = self.setup_adapter()
        session.require_safe_cleanup.side_effect = cow_lifecycle.RecoveryRequired("journal retained")
        def install(*args):
            fake.unmount_owned(Path("/mnt"), "8:1", ("17", "/"))
        original.side_effect = install
        with (patch.object(cow_lifecycle, "live_media_active", return_value=True),
              patch.object(cow_lifecycle, "LiveCowSession", return_value=session),
              patch.object(securityops_os, "_trusted_release_executable", return_value=profile)):
            with self.assertRaisesRegex(core.InstallError, "journal retained"):
                fake.install_system(options, "ERASE /dev/vda", "unused", None)
        unmount.assert_not_called()

    def test_non_live_install_does_not_enter_cow(self):
        fake, options, source, profile, config, lock, session, provider, original, _ = self.setup_adapter()
        with (patch.object(cow_lifecycle, "live_media_active", return_value=False),
              patch.object(cow_lifecycle, "LiveCowSession") as constructor):
            fake.install_system(options, "ERASE /dev/vda", "unused", None)
        original.assert_called_once()
        constructor.assert_not_called()

    def test_mismatched_release_identity_never_calls_cow_init(self):
        fake, options, source, profile, config, lock, session, provider, original, _ = self.setup_adapter(mismatch=True)
        def install(*args):
            fake.run(["guix", "time-machine", "-C", str(source / "channels.guix"),
                      "--", "system", "init", str(config), "/mnt", "--fallback"])
        original.side_effect = install
        with (patch.object(cow_lifecycle, "live_media_active", return_value=True),
              patch.object(cow_lifecycle, "LiveCowSession", return_value=session),
              patch.object(securityops_os, "_trusted_release_executable", return_value=profile),
              patch.object(securityops_os, "_stage_provider") as stage):
            with self.assertRaisesRegex(core.InstallError, "channel identity"):
                fake.install_system(options, "ERASE /dev/vda", "unused", None)
        session.initialize.assert_not_called()
        stage.assert_not_called()


if __name__ == "__main__":
    unittest.main()
