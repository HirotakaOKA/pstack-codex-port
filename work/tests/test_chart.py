"""Exercise the installed statechart entry against recorded data. No TLC, Lake, Lean or network."""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from check import UP, PLUGIN

CORPUS = UP / 'skills/statechart/scripts/test'
RUN = PLUGIN / 'skills/statechart/scripts/statechart'
FAKE = r'''#!/usr/bin/env python3
import json,os,sys,time,re,shutil
from pathlib import Path
args=sys.argv[1:]
src=Path(os.environ['RECORDS'])
if '--version' in args:
    if os.environ.get('READY'):
        Path(os.environ['READY']).touch()
        until=time.monotonic()+6
        while not Path(os.environ['RESUME']).exists():
            if time.monotonic()>until:
                sys.exit(2)
            time.sleep(.025)
    print('Lean (version '+os.environ.get('PIN','4.34.1')+')')
elif args[0]=='setup-file':
    assert args[1:]==['Clean.lean'] and Path.cwd().name=='Clean'
    Path(os.environ['LAKE_MARK']).write_text(args[1])
    print(json.dumps({'name':'Clean','isModule':False,'importArts':{}}))
elif '--run' in args:
    output=Path(args[args.index('--run')+3])
    assert output.name=='facts.ndjson' and output.parent.name.startswith('statechart-lean-')
    output.write_text(json.dumps(json.loads((src/'facts.json').read_text()))+'\n')
else:
    if os.environ.get('WAIT'):
        Path(os.environ['WAIT']).touch()
        time.sleep(12)
    cfg=Path(args[args.index('-config')+1]).stem if '-config' in args else 'sany'
    text=(src/(cfg+'.out')).read_text()
    if cfg=='ChartRun':
        dest=Path(args[args.index('-dump')+2]+'.dot')
        assert dest.parent==Path.cwd() and dest.name=='graph.dot'
        shutil.copyfile(src/'graph.dot',dest)
        tag=re.search(r'"chart-[0-9a-f]{32}"',Path('ChartRun.tla').read_text()).group()
        text=re.sub(r'(<<\s*)"chart"(?=,)',lambda m:m.group(1)+tag,text)
    if os.environ.get('COUNT') and cfg=='verdict-1':
        text=text.replace('4 distinct states found',os.environ['COUNT']+' distinct states found')
    sys.stdout.write(text)
    status=src/(cfg+'.exit')
    sys.exit(int(status.read_text()) if status.exists() else 0)
'''


@unittest.skipUnless(sys.platform.startswith('linux'),'POSIX fixture drivers are Linux-only')
class Charts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='chart 結果 ')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        tools = self.root/'bin'
        tools.mkdir()
        for name in ['java','lake','lean']:
            f = tools/name
            f.write_text(FAKE)
            f.chmod(0o700)
        self.jar = self.root/'fixture.jar'
        self.jar.touch()
        self.env = dict(PATH=os.environ['PATH'],HOME=str(self.root),TMPDIR=str(self.root),
                        LANG='C.UTF-8',TLA2TOOLS=str(self.jar),JAVA=str(tools/'java'),
                        LEAN_SYSROOT=str(self.root))

    def call(self, kind, name, out, *args, env=None, wait=False):
        src = CORPUS/kind/name
        p = self.root/name
        if not p.exists():
            p.mkdir()
            for f in src.iterdir():
                if f.suffix in ('.lean','.tla','.cfg'):
                    shutil.copyfile(f,p/f.name)
        prog = [str(RUN)]
        if kind=='corpus': prog += [str(p/(name+'.tla'))]
        else: prog += [str(p/(name+'.lean')), 'main']
        proc = subprocess.Popen(prog+['--out',str(out),*map(str,args)], cwd=self.root,
            env=dict(self.env if env is None else env,RECORDS=str(src)),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if wait:
            return proc
        stdout,stderr=proc.communicate(timeout=20)
        return proc.returncode,stdout.decode(),stderr.decode()

    def test_T11_TLC_recordings(self):
        checked=0
        for src in sorted((CORPUS/'corpus').iterdir()):
            if not src.is_dir() or (src/'view.mjs').exists():
                continue
            with self.subTest(model=src.name):
                out=self.root/('出力 '+src.name)
                if checked%2==0: out.mkdir()
                code,stdout,stderr=self.call('corpus',src.name,out)
                expected=1 if (src/'verdict-1.exit').exists() else 0
                self.assertEqual(code,expected,stderr[:600])
                self.assertIn('Wrote',stdout)
                for filename in ['chart.mmd','report.md']:
                    self.assertEqual((out/filename).read_bytes(),(src/filename).read_bytes(),filename)
                checked+=1
        self.assertEqual(checked,24)

    def test_T11_Lean_recordings(self):
        checked=0
        for src in sorted((CORPUS/'lean-corpus').iterdir()):
            if not src.is_dir(): continue
            with self.subTest(proof=src.name):
                out=self.root/('結果 '+src.name)
                code,stdout,stderr=self.call('lean-corpus',src.name,out)
                self.assertEqual(code,int((src/'expected.exit').read_text()),stderr[:600])
                self.assertIn('Wrote',stdout)
                expected = {f.name for f in src.glob('*.mmd')} | {'report.md', 'facts.json'}
                self.assertEqual({f.name for f in out.iterdir()},expected)
                self.assertEqual(json.loads((out/'facts.json').read_text()),json.loads((src/'facts.json').read_text()))
                for filename in expected - {'facts.json'}:
                    self.assertEqual((out/filename).read_bytes(),(src/filename).read_bytes(),filename)
                checked+=1
        self.assertEqual(checked,10)

    def test_T11_reported_threshold(self):
        for count in [500,501]:
            out=self.root/str(count)
            code,_,stderr=self.call('corpus','Counter',out,env=dict(self.env,COUNT=str(count)))
            self.assertEqual(code,0,stderr[:400])
            self.assertEqual((out/'chart.mmd').exists(),count==500)

    def test_T11_no_side_effects(self):
        out=self.root/'protected'
        out.mkdir()
        (out/'prior').write_text('keep')
        self.assertEqual(self.call('corpus','Counter',out)[0],2)
        self.assertEqual((out/'prior').read_text(),'keep')
        alias=self.root/'alias'
        empty=self.root/'empty'
        empty.mkdir()
        alias.symlink_to(empty)
        self.assertEqual(self.call('corpus','Counter',alias)[0],2)
        self.assertEqual(list(empty.iterdir()),[])
        dest=self.root/'never'
        view=self.root/'view.mjs'
        view.write_text('throw new Error("unexpected execution")')
        code,_,stderr=self.call('corpus','Counter',dest,'--view',view)
        self.assertEqual(code,2)
        self.assertIn('--trust-view',stderr)
        self.assertNotIn('unexpected execution',stderr)
        self.assertEqual(self.call('corpus','Counter',dest,'--tactics')[0],2)
        self.assertEqual(self.call('lean-corpus','Clean',dest,'--config','file')[0],2)
        self.assertEqual(self.call('lean-corpus','Clean',dest,env=dict(self.env,PIN='4.33.0'))[0],2)
        for key,kind,name in [('TLA2TOOLS','corpus','Counter'),('LEAN_SYSROOT','lean-corpus','Clean')]:
            env=self.env.copy()
            env.pop(key)
            code,_,err=self.call(kind,name,dest,env=env)
            self.assertEqual(code,2)
            self.assertIn(key,err)
        self.assertFalse(dest.exists())

    def test_T11_interrupt(self):
        for sig in (signal.SIGINT,signal.SIGTERM):
            out=self.root/'interrupted'
            marker=self.root/str(int(sig))
            proc=self.call('corpus','Counter',out,env=dict(self.env,WAIT=str(marker)),wait=True)
            try:
                limit=time.monotonic()+8
                while not marker.exists() and time.monotonic()<limit: time.sleep(.025)
                self.assertTrue(marker.exists())
                proc.send_signal(sig)
                _,err=proc.communicate(timeout=5)
                self.assertEqual(proc.returncode,128+int(sig),err[:500])
                self.assertFalse(out.exists())
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.communicate()

    def test_T11_reject_ambiguous_and_non_files(self):
        out = self.root/'original'
        other = self.root/'elsewhere'
        custom = self.root/'local labels.mjs'
        custom.write_text('export const title = "Local demonstration"\n')
        second = self.root/'2nd.mjs'
        second.write_text('export const title = "Second"\n')
        for index,(kind,name,args) in enumerate([
            ('corpus','Counter',['--out',other]),
            ('corpus','Counter',['--view',custom,'--view',second,'--trust-view']),
            ('corpus','Counter',['--trust-view','--trust-view','--view',custom]),
            ('corpus','Counter',['--view','  ','--trust-view']),
            ('corpus','Counter',['--config',self.root]),
            ('lean-corpus','Clean',['--allow-lake','--allow-lake']),
            ('lean-corpus','Clean',['--tactics','--tactics'])]):
            out=self.root/('example '+str(index))
            with self.subTest(args=args):
                code,stdout,stderr=self.call(kind,name,out,*args)
                self.assertEqual(code,2,(args,stderr[:250]))
                self.assertNotIn('Wrote',stdout)
                self.assertFalse(out.exists())
        self.assertFalse(other.exists())
        view_alias=self.root/'view-link.mjs'
        view_alias.symlink_to(custom)
        self.assertEqual(self.call('corpus','Counter',out,'--view',view_alias,'--trust-view')[0],2)
        lean_file=self.root/'Clean/Clean.lean'
        lean_file.unlink()
        lean_file.mkdir()
        self.assertEqual(self.call('lean-corpus','Clean',out)[0],2)
        self.assertFalse(out.exists())

    def test_T11_explicit_lake_only(self):
        out=self.root/'result'
        marker=self.root/'lake-called'
        p=self.root/'Clean'
        p.mkdir()
        shutil.copyfile(CORPUS/'lean-corpus/Clean/Clean.lean',p/'Clean.lean')
        (p/'lakefile.toml').write_text('name = "synthetic"\n')
        approved=dict(self.env,LAKE_MARK=str(marker),PSTACK_LAKE='authorized')
        code,_,err=self.call('lean-corpus','Clean',out,env=approved)
        self.assertEqual(code,2,err)
        self.assertIn('--allow-lake',err)
        self.assertFalse(out.exists() or marker.exists())
        code,_,err=self.call('lean-corpus','Clean',out,'--allow-lake',env=approved)
        self.assertEqual(code,0,err)
        self.assertEqual(marker.read_text(),'Clean.lean')
        self.assertTrue((out/'report.md').is_file())


    def test_T11_views_use_local_labels_only(self):
        # Do not import any module bundled in a corpus. Exercise the recorded graphs with a local view.
        custom=self.root/'local labels.mjs'
        custom.write_text('export const title = "Local demonstration"\n')
        sources=sorted(p.parent for p in (CORPUS/'corpus').glob('*/view.mjs'))
        self.assertEqual(len(sources),9)
        for src in sources:
            with self.subTest(model=src.name):
                out=self.root/('出力 '+src.name)
                code,stdout,stderr=self.call('corpus',src.name,out,'--view',custom,'--trust-view')
                self.assertEqual(code,1 if (src/'verdict-1.exit').exists() else 0,stderr[:600])
                self.assertIn('Wrote',stdout)
                self.assertIn('Local demonstration',(out/'chart.mmd').read_text())
                self.assertTrue((out/'report.md').read_text().strip())
                self.assertNotIn('unexpected execution',stderr)

    def test_T11_changed_directory_is_not_replaced(self):
        for original in [False,True]:
            with self.subTest(original=original):
                out=self.root/('reserved '+str(original))
                if original: out.mkdir()
                ready=self.root/('start '+str(original))
                resume=self.root/('go '+str(original))
                env=dict(self.env,READY=str(ready),RESUME=str(resume))
                p=self.call('lean-corpus','Clean',out,env=env,wait=True)
                try:
                    limit=time.monotonic()+6
                    while not ready.exists() and time.monotonic()<limit: time.sleep(.025)
                    self.assertTrue(ready.is_file())
                    if original: out.rename(self.root/'kept')
                    out.mkdir()
                    resume.touch()
                    stdout,stderr=p.communicate(timeout=8)
                    self.assertEqual(p.returncode,2,stderr[:200])
                    self.assertIn(b'Output changed',stderr)
                    self.assertNotIn(b'Wrote',stdout)
                    self.assertEqual(list(out.iterdir()),[])
                finally:
                    if p.poll() is None:
                        resume.touch()
                        p.communicate(timeout=12)
