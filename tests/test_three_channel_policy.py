import unittest
from guix_installer import channels, core

class ReducedChannels(unittest.TestCase):
    def test_catalog_is_exact(self):
        self.assertEqual(tuple(channels.CHANNELS), ('guix', 'nonguix', 'securityops'))
        self.assertEqual(channels.OPTIONAL_NAMES, ('nonguix', 'securityops'))
    def test_securityops_depends_on_nonguix(self):
        self.assertEqual(channels.normalize(('securityops',)), ('nonguix', 'securityops'))
    def test_pure_choice_stays_one_channel(self):
        self.assertEqual(channels.normalize((), 'linux-libre'), ())
        self.assertNotIn("(name 'nonguix)", channels.render((), 'linux-libre'))
    def test_retired_inputs_refused(self):
        for name in ('radix','rosenthal','small-guix','gocix','sops-guix'):
            with self.subTest(name=name), self.assertRaises(core.InstallError):
                core.validate_options(core.Options(channels=(name,)))
            with self.subTest(name=name), self.assertRaises(ValueError):
                channels.render((name,))
    def test_exact_release_pins(self):
        expected={'guix':'6014a8bbc0a2275d2078b4a2a3a36dc7a046f02a','nonguix':'c241d19ff840dc75556f722b231760d119b6adea','securityops':'3bc183e63eb41edebc6d95251d8d78199c47618c'}
        self.assertEqual({k:v.commit for k,v in channels.CHANNELS.items()},expected)
        self.assertEqual(channels.CHANNELS['securityops'].introduction[0],'1662809a25bf267088b0c066eed8992bd52da8d7')
