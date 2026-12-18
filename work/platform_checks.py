"""Same trusted inputs through the native wrappers and their Node targets, without network."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from check import DIST, read


def native(kind, stem, target, args):
    if kind=='node':
        return ['node',str(stem.parent/target),*args]
    if kind=='sh':
        return [str(stem if stem.name in ['watch-pr','statechart'] else stem.with_suffix('.sh')),*args]
    if kind=='cmd':
        # All argument values are internal literals or temporary paths. No arbitrary shell input.
        return ['cmd.exe','/D','/V:OFF','/C','call',stem.name+'.cmd',*args]
    return [kind,'-NoProfile','-NonInteractive','-File',str(stem.with_suffix('.ps1')),*args]


def run(root):
    pack=root/'pstack 空 白'
    shutil.copytree(DIST,pack)
    skill=pack/'plugins/pstack/skills'
    samples=[('pstack','pstack.mjs','verify',0), ('pstack','pstack.mjs','show bro',0),
             ('pstack','pstack.mjs','show missing',2), ('pstack','pstack.mjs','list',0)]
    methods=['node','sh'] if os.name!='nt' else ['node','cmd','powershell.exe']
    if os.name=='nt' and shutil.which('pwsh.exe'):
        methods.append('pwsh.exe')
    count=0
    def compare(stem,target,args,code,stdin=b'',writes=False):
        nonlocal count
        baseline=None
        for kind in methods:
            dest=root/('ログ '+kind+'.tsv')
            passed=[str(dest) if x=='OUTPUT' else x for x in args]
            cmd=native(kind,stem,target,passed)
            p=subprocess.run(cmd,cwd=stem.parent,capture_output=True,input=stdin,timeout=20)
            if p.returncode!=code:
                raise AssertionError((kind,stem.name,args,p.returncode,p.stderr[:240]))
            result=(p.stdout.replace(b'\r\n',b'\n'),p.stderr.replace(b'\r\n',b'\n'))
            if writes:
                lines=read(dest).splitlines()
                if len(lines)!=2 or lines[-1].count('\t')!=5:
                    raise AssertionError('invalid log')
                result=result+(lines[0],lines[1].split('\t')[1:])
            if baseline is not None and result!=baseline:
                raise AssertionError((kind,stem.name,args,'differs from direct Node'))
            baseline=result
        count+=1

    for stem,target,args,status in samples:
        compare(pack/stem,target,args.split(),status)
    chart=skill/'statechart/scripts/statechart'
    watch=skill/'poteto-mode/scripts/watch-pr/watch-pr'
    for base,code in [(chart,2),(watch,64)]:
        compare(base,'main.mjs',['--help'],0)
        compare(base,'main.mjs',['--bad-option'],code)
    audit=skill/'poteto-mode/scripts/worktree-audit'
    compare(audit,'worktree-audit.mjs',['--help'],0)
    compare(audit,'worktree-audit.mjs',['--bad-option'],2)
    model=skill/'setup-pstack/models'
    data=read(model.with_suffix('.md')).split('```json')[1].split('```')[0].encode('utf8')
    compare(model,'models.mjs',['-'],0,data)
    compare(model,'models.mjs',['-'],1,b'{}')
    compare(model,'models.mjs',['-'],2,b'{')
    benny=pack/'automations/benny/guard'
    compare(benny,'guard.mjs',[],0,(benny.parent/'example.json').read_bytes())
    compare(benny,'guard.mjs',[],1,b'{"stage":"triage"}')
    compare(benny,'guard.mjs',[],2,b'{}')
    hist=skill/'recall/scripts/history'
    f=root/'読取 素材.jsonl'
    f.write_bytes(b'{"project":"demo","id":"prior","kind":"main","at":"2026-12-18T00:00:00Z","text":"topic"}\r\n')
    compare(hist,'history.mjs',[str(f),'demo','now','topic','--at','2026-12-18T01:00:00Z'],0)
    compare(hist,'history.mjs',[],2)
    log=skill/'show-me-your-work/scripts/log'
    compare(log,'log.mjs',['--stdin','OUTPUT'],0,json.dumps(['開始','abc','why','a\tb','done']).encode(),True)
    compare(log,'log.mjs',['--stdin','OUTPUT'],1,b'[]')
    if os.name=='posix':
        only=root/'only'
        only.mkdir()
        (only/'dirname').symlink_to(shutil.which('dirname'))
        for base in [pack/'pstack',chart,watch,audit,model,benny,hist,log]:
            p=subprocess.run(native('sh',base,'',[]),env={'PATH':str(only)},capture_output=True,timeout=5)
            if p.returncode!=127 or b'Node.js is required' not in p.stderr:
                raise AssertionError('missing runtime '+base.name)
        print('Linux sh missing Node: 8 exits at 127')
    print('T10/T23',', '.join(methods),count,'identical outcomes over 8 launchers')


if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='ps ') as tmp:
        run(Path(tmp))
