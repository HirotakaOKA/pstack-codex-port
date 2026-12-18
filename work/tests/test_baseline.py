import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import check


class Baseline(unittest.TestCase):
    def test_T01_damage(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / 'copy'
            shutil.copytree(check.UP, root)
            for path in ['.gitignore', 'plugin.json', 'LICENSE']:
                f = root / path
                b = f.read_bytes()
                for damaged in (b + b'\n', b.replace(b'\n', b'\r\n'), b[:-1]):
                    f.write_bytes(damaged)
                    with self.assertRaises(ValueError):
                        check.original(root)
                f.write_bytes(b)
            f = root / 'LICENSE'
            f.chmod(0o755)
            with self.assertRaises(ValueError):
                check.original(root)
            f.chmod(0o644)
            (root / 'extra').touch()
            with self.assertRaises(ValueError):
                check.original(root)
            (root / 'extra').unlink()
            (root / '.gitignore').unlink()
            with self.assertRaises(ValueError):
                check.original(root)

    def test_T03_implicit_selection_is_not_a_default(self):
        with TemporaryDirectory() as tmp:
            dist = Path(tmp) / 'dist'
            shutil.copytree(check.DIST, dist)
            p = dist / 'plugins/pstack'
            f = p / 'skills/teach/agents/openai.yaml'
            f.write_text('policy:\n  allow_implicit_invocation: true\n')
            with self.assertRaisesRegex(ValueError, 'teach policy'):
                check.manifest(p)
            f.unlink()
            with self.assertRaisesRegex(ValueError, 'targets'):
                check.manifest(p)

    def test_T01_source_identity(self):
        with TemporaryDirectory() as tmp:
            doc=Path(tmp)/'record.md'
            reference=(check.ROOT/'provenance/README.md').read_text()
            for before,after in [(check.SOURCE_COMMIT,'0'*40),(check.SNAPSHOT,'a'*40),
                                 ('0.15.51','0.15.52'),('cursor/plugins','elsewhere/pstack')]:
                with self.subTest(source=before):
                    doc.write_text(reference.replace(before,after))
                    with self.assertRaisesRegex(ValueError,'identity'):
                        check.provenance(doc)
