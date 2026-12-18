import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from check import DIST, PLUGIN, UP, read, tree
from package import approved, export, validate, LIST


class Package(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='pstack 配布 ')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root/'製品 copy'
        shutil.copytree(DIST,self.out)

    def entry(self, *args, status=0):
        cmd = ['node',str(self.out/'pstack.mjs')] if os.name=='nt' else [str(self.out/'pstack.sh')]
        proc = subprocess.run(cmd+list(map(str,args)), cwd=self.root, capture_output=True,timeout=15)
        self.assertEqual(status,proc.returncode,proc.stderr[:300])
        return proc.stdout

    def test_T01_T10_allowlist_and_export(self):
        dest = self.root/'新しい 配布物'
        self.assertEqual(export(dest),tree(DIST).hex())
        self.assertEqual(len(approved()),292)
        with self.assertRaises(FileExistsError): export(dest)
        own = {p.relative_to(dest).as_posix() for p in dest.rglob('*') if p.is_file()}
        self.assertEqual(own,approved().keys())
        allowed = {'.agents','.gitattributes','plugins','automations','docs','README.md','SHA256SUMS',
                   'pstack.cmd','pstack.ps1','pstack.sh','pstack.mjs'}
        self.assertEqual({p.name for p in dest.iterdir()},allowed)
        for path in ['work/review.md','plugins/pstack/work/plan.md','upstream/pstack/plugin.json',
                    'plugins/pstack/.env','plugins/pstack/agents/alias.md','docs/guide/tests/test.md','empty/']:
            with self.subTest(path=path):
                target=dest/path
                if path.endswith('/'):
                    target.mkdir()
                else:
                    target.parent.mkdir(parents=True,exist_ok=True)
                    target.write_text('x')
                with self.assertRaises(ValueError): validate(dest,True)
                if target.is_file(): target.unlink()
                current=target if target.is_dir() else target.parent
                while current!=dest and not any(current.iterdir()):
                    current.rmdir()
                    current=current.parent
        self.assertEqual(validate(dest),tree(DIST).hex())

    def test_T01_T23_portable_paths(self):
        table = self.root/'table'
        for row in ['100644  ../plan.md','100644  readme.MD','100644  AUX.txt','100644  temp/a./file',
                    '100644  .github/workflows/not-allowed.yml','100755  work/documentation.md']:
            table.write_text('\n'.join(sorted([*read(LIST).splitlines(),row]))+'\n')
            with self.assertRaises(ValueError): approved(table)
        if os.name=='posix':
            entry=self.out/'pstack.sh'
            entry.chmod(0o644)
            with self.assertRaises(ValueError): validate(self.out)
            entry.chmod(0o755)
            (self.out/'alias').symlink_to(self.out/'README.md')
            with self.assertRaises(ValueError): validate(self.out)
            self.entry('verify',status=2)

    def test_T10_T20_user_entry(self):
        self.assertIn(b'60 skills',self.entry('verify'))
        names=[s.removeprefix('$pstack:') for s in self.entry('list').decode().splitlines()]
        self.assertEqual(names,sorted(p.parent.name for p in (UP/'skills').glob('*/SKILL.md')))
        self.assertEqual(self.entry('show','poteto-mode'),(PLUGIN/'skills/poteto-mode/SKILL.md').read_bytes())
        for args in [('install',),('show','../README'),('show','unknown'),('list','extra'),
                     ('verify','--cache'),('verify','--cache',self.root/'uninstalled')]:
            self.entry(*args,status=2)
        copy=self.root/'導入 cache'
        shutil.copytree(PLUGIN,copy)
        self.assertIn(b'cache files match',self.entry('verify','--cache',copy))
        (copy/'skills/bro/SKILL.md').unlink()
        self.entry('verify','--cache',copy,status=2)
        (self.out/'work.md').touch()
        self.entry('verify',status=2)
        (self.out/'work.md').unlink()
        p=self.out/'plugins/pstack/skills/teach/SKILL.md'
        saved=p.read_bytes()
        p.write_bytes(b'X'+saved[1:])
        self.entry('list',status=2)
        with self.assertRaises(ValueError): validate(self.out)
        p.write_bytes(saved)
        self.entry('verify')
        p=self.out/'SHA256SUMS'
        before=p.read_bytes()
        for damaged in [b'',before[:-1],before+before, before+b'bad record\n']:
            p.write_bytes(damaged)
            self.entry('verify',status=2)

    def test_T22_bundle_links_and_policies(self):
        for p in (UP/'skills').glob('*/references/**/*'):
            if p.is_file():
                self.assertTrue((PLUGIN/p.relative_to(UP)).is_file(),p)
        tpl = 'skills/show-me-your-work/references/decision-log-template.tsv'
        self.assertEqual((UP/tpl).read_bytes(),(PLUGIN/tpl).read_bytes())
        self.assertEqual(len(list((DIST/'docs/guide').glob('??-*.md'))),10)
        for p in (PLUGIN/'skills').glob('*/SKILL.md'):
            self.assertLessEqual(p.stat().st_size,7600,p)
            if p.parent.name.startswith('principle-'):
                self.assertIn(p.parent.name,read(DIST/'docs/guide/08-principles.md'))
        self.assertEqual(read(PLUGIN/'skills/poteto-mode/principles.md').count('\n- **'),24)
        for p in DIST.rglob('*.cmd'):
            lines=p.read_bytes()
            self.assertNotIn(b'\n',lines.replace(b'\r\n',b''))
            self.assertIn(b'%%~$PATH:I',lines)
            self.assertIn(b'exit /b %errorlevel%',lines)
            ps1=read(p.with_suffix('.ps1'))
            self.assertIn('exit $LASTEXITCODE',ps1)
            self.assertIn('node.exe',ps1)
            self.assertNotIn('ExecutionPolicy',ps1)
            self.assertNotIn('Invoke-Expression',ps1)

    def test_T20_distinguish_cache_and_separate_source(self):
        src=self.out/'plugins/pstack'
        self.entry('verify','--cache',src,status=2)
        self.entry('verify','--cache',src.absolute()/'skills/..',status=2)
        if os.name=='posix':
            alias=self.root/'source alias'
            alias.symlink_to(src,target_is_directory=True)
            self.entry('verify','--cache',alias,status=2)
            alias.unlink()
            src_file=src/'plugin.json'
            kept=self.root/'shared'
            os.link(src_file,kept)
            self.entry('verify',status=2)
            kept.unlink()
            self.entry('verify')
            wrong=src/'skills/teach/SKILL.md'
            wrong.chmod(0o755)
            self.entry('verify',status=2)
            wrong.chmod(0o644)
            self.entry('verify')
        copy=self.root/'キャッシュ copy'
        shutil.copytree(src,copy)
        self.assertIn(b'cache files match',self.entry('verify','--cache',copy))
        (copy/'plugin.json').write_bytes(b'{}')
        self.entry('verify','--cache',copy,status=2)
        self.entry('verify')
