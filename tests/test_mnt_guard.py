import os, tempfile, unittest
from pathlib import Path
from unittest import mock
try:
    from guix_installer import cow_lifecycle as cow
except ModuleNotFoundError:
    import cow_lifecycle as cow

@unittest.skipUnless(os.geteuid()==0, 'isolated root fixture only')
class TargetModeTests(unittest.TestCase):
    def target(self, mode):
        p=Path(tempfile.mkdtemp(prefix='cow-mnt-mode.',dir=os.getcwd()))
        p.chmod(mode)
        sess=cow.LiveCowSession(p,None,[])
        sess.target=p
        return p,sess

    def test_release_iso_root_mode(self):
        p,s=self.target(0o555)
        s.require_empty_target()
        self.assertEqual(p.stat().st_mode & 0o777,0o555)

    def test_original_target_mode(self):
        p,s=self.target(0o755)
        s.require_empty_target()

    def test_no_broader_permissions(self):
        for mode in (0o777,0o775,0o757,0o700,0o557,0o2755,0o1755):
            with self.subTest(mode=mode):
                _,s=self.target(mode)
                with self.assertRaisesRegex(ValueError,'Unsafe root-owned directory'):
                    s.require_empty_target()

    def test_nonroot_owner(self):
        p,s=self.target(0o755)
        os.chown(p,65534,65534)
        with self.assertRaisesRegex(ValueError,'Unsafe root-owned directory'):
            s.require_empty_target()

    def test_symlink(self):
        p,s=self.target(0o555)
        link=p.with_name(p.name+'.link')
        link.symlink_to(p); s.target=link
        with self.assertRaisesRegex(ValueError,'Unsafe root-owned directory'):
            s.require_empty_target()

    def test_occupied(self):
        p,s=self.target(0o755)
        (p/'fixture').write_text('preserve')
        p.chmod(0o555)
        with self.assertRaisesRegex(ValueError,'occupied'):
            s.require_empty_target()
        self.assertEqual((p/'fixture').read_text(),'preserve')

    def test_mounted_descendant(self):
        p,s=self.target(0o555)
        snapshot=f'10 1 0:1 / / rw - overlay overlay rw\n11 10 8:1 / {p}/boot rw - ext4 /dev/sda rw\n'
        with mock.patch.object(Path,'read_text',return_value=snapshot):
            with self.assertRaisesRegex(ValueError,'occupied'):
                s.require_empty_target()

    def test_runtime_unchanged(self):
        p,_=self.target(0o555)
        with self.assertRaisesRegex(ValueError,'Unsafe root-owned directory'):
            cow._root_directory(p,0o700)

if __name__=='__main__':
    unittest.main()
