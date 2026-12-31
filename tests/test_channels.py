import unittest

from guix_installer import channels, core


class ChannelSelectionTests(unittest.TestCase):
    def test_dependencies_close_automatically(self):
        self.assertEqual(
            channels.normalize(("securityops",), "linux-libre"),
            ("nonguix", "securityops"),
        )

    def test_blob_kernels_require_nonguix(self):
        self.assertIn("nonguix", channels.normalize((), "linux"))
        self.assertIn("nonguix", channels.normalize((), "zen"))
        self.assertIn("nonguix", channels.normalize((), "securityops"))
        self.assertNotIn("nonguix", channels.normalize((), "linux-libre"))

    def test_unknown_channels_are_refused(self):
        with self.assertRaises(core.InstallError):
            core.validate_options(core.Options(channels=("typo-channel",)))

    def test_render_pins_and_introductions(self):
        text = channels.render(("securityops",), "linux-libre")
        self.assertIn("(list\n", text)
        self.assertIn("(name 'guix)", text)
        self.assertIn('(commit "6014a8bbc0a2275d2078b4a2a3a36dc7a046f02a")', text)
        self.assertIn('(commit "3bc183e63eb41edebc6d95251d8d78199c47618c")', text)
        self.assertIn("(openpgp-fingerprint", text)

    def test_xlibre_now_comes_from_securityops(self):
        selected = channels.normalize(("securityops",), "linux-libre", "xmonad-xlibre")
        self.assertIn("securityops", selected)
        self.assertNotIn("guix-xlibre", channels.OPTIONAL_NAMES)

    def test_retired_channels_never_render(self):
        for name in ("radix", "rosenthal", "small-guix", "gocix", "sops-guix"):
            with self.assertRaises(ValueError):
                channels.render((name,), "linux-libre")

    def test_selected_descriptions_exist_in_both_languages(self):
        for channel in channels.CHANNELS.values():
            self.assertEqual(len(channel.description), 2)
            self.assertTrue(all(channel.description))


if __name__ == "__main__":
    unittest.main()
