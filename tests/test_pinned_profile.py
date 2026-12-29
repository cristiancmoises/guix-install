import unittest
from pathlib import Path
from guix_installer import securityops_os

class PinnedProfileTests(unittest.TestCase):
    P = "/gnu/store/cln21askrnf1yci82lv4bgmzm2lvy65b-profile/bin/guix"
    LOCK = "(list (channel (name 'guix) (commit \"abc\")))\n"
    CMD = ["guix", "time-machine", "-C", "/tmp/channels.scm", "--", "system", "build", "--dry-run", "/tmp/config.scm"]

    def select(self, **kw):
        args = dict(command=self.CMD, selected_lock=self.LOCK, release_lock=self.LOCK,
                    profile=self.P, described_lock=self.LOCK.rstrip())
        args.update(kw)
        self.assertTrue(hasattr(securityops_os, 'select_pinned_command'), 'bundled profile selection not implemented')
        return securityops_os.select_pinned_command(**args)

    def test_release_exact_pin_uses_bundled_executable(self):
        self.assertEqual(self.select(), [self.P, "system", "build", "--dry-run", "/tmp/config.scm"])

    def test_different_selection_stays_on_authenticated_time_machine(self):
        self.assertIsNone(self.select(selected_lock=self.LOCK+"; different"))

    def test_mismatched_profile_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "channel"):
            self.select(described_lock="(list)")

    def test_unrecognized_time_machine_switch_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unsupported"):
            self.select(command=self.CMD[:4]+["--disable-authentication"]+self.CMD[4:])

    def test_non_store_path_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "store"):
            self.select(profile="/tmp/guix")

    def test_release_dry_run_uses_scoped_worker(self):
        self.assertTrue(hasattr(securityops_os, "make_preflight_command"))
        provider = Path("/gnu/store/example-release")
        config = Path("/tmp/config.scm")
        urls = "https://example.invalid"
        cmd = securityops_os.make_preflight_command(self.CMD, provider, config, urls, self.P)
        self.assertEqual(cmd, [self.P, "repl", "-q", "-L", str(provider), "--",
                               str(provider / "securityops/installer/system-preflight.scm"),
                               str(provider), urls, str(config)])
        fallback = securityops_os.make_preflight_command(self.CMD, provider, config, urls, None)
        self.assertEqual(fallback[:5], ["guix", "time-machine", "-C", "/tmp/channels.scm", "--substitute-urls="+urls])
        self.assertEqual(fallback[5:], ["--"] + cmd[1:])
        with self.assertRaises(ValueError):
            securityops_os.make_preflight_command(self.CMD[:-2]+["--foo", str(config)], provider, config, urls, self.P)

    def test_describe_and_init_exact(self):
        for cmd in [self.CMD[:5]+["describe"], self.CMD[:5]+["system","init","/mnt/etc/config.scm","/mnt","--fallback"]]:
            self.assertEqual(self.select(command=cmd),[self.P]+cmd[5:])
