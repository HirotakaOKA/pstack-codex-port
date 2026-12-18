"""Linux CLI integration using an empty disposable home. No login, real inference or delegated commands.
--offline uses libseccomp to allow Unix sockets only in this process tree.
--capture runs a fixed local stream on 127.0.0.1. Only use in an isolated environment.
"""
import sys,os,shutil,tempfile,subprocess,json,ctypes,socket,errno
from pathlib import Path

def offline():
    # In the expendable process tree only, deny creation of IP sockets.
    sec = ctypes.CDLL('libseccomp.so.2')
    ptr = ctypes.c_void_p
    sec.seccomp_init.restype = ptr
    class Compare(ctypes.Structure):
        _fields_ = [('arg',ctypes.c_uint), ('op',ctypes.c_uint),
                    ('datum_a',ctypes.c_uint64), ('datum_b',ctypes.c_uint64)]
    ctx = ptr(sec.seccomp_init(0x7fff0000))
    if not ctx.value:
        raise RuntimeError('seccomp unavailable')
    number = sec.seccomp_syscall_resolve_name(b'socket')
    # Block every socket other than AF_UNIX. SCMP_CMP_NE = 1.
    check = Compare(0, 1, int(socket.AF_UNIX), 0)
    if number < 0 or sec.seccomp_rule_add_array(ctx,0x50000|errno.EACCES,number,1,ctypes.byref(check)):
        raise RuntimeError('socket policy')
    if sec.seccomp_load(ctx):
        raise RuntimeError('socket policy load')
    sec.seccomp_release(ctx)
    for af in [socket.AF_INET,socket.AF_INET6]:
        try:
            socket.socket(af)
        except PermissionError:
            continue
        raise RuntimeError('socket creation unexpectedly permitted')
    
def fixture(root):
    market = root / 'pstack 体験'
    shutil.copytree(Path('distribution').resolve(),market)
    home = root / 'home'
    project = root / 'プロジェクト 例'
    home.mkdir(mode=0o700)
    sock = root/"runtime"
    sock.mkdir(mode=0o700)
    tmp = root/"temp"
    tmp.mkdir(mode=0o700)
    project.mkdir()
    config = home/'.codex'
    config.mkdir(mode=0o700)
    env = {'HOME':str(home),'CODEX_HOME':str(config),'PATH':os.environ['PATH'],
           'LANG':'C.UTF-8','TMPDIR':str(tmp),'XDG_RUNTIME_DIR':str(sock),'TERM':'dumb',
           'XDG_CONFIG_HOME':str(home/'.config'),'XDG_CACHE_HOME':str(home/'.cache'),
           'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull,'GIT_TERMINAL_PROMPT':'0'}
    env.update(HTTPS_PROXY='http://127.0.0.1:1',HTTP_PROXY='http://127.0.0.1:1',ALL_PROXY='http://127.0.0.1:1')
    return market,project,config,env

def rpc(env, project):
    import select,time
    p = subprocess.Popen(['codex','app-server','--listen','stdio://'],cwd=project,env=env,
        stdout=subprocess.PIPE,stdin=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0)
    def send(method,params,i=None):
        data = {'method': method, 'params':params, 'jsonrpc':'2.0'}
        if i is not None:
            data['id']=i
        p.stdin.write((json.dumps(data)+'\n').encode())
        if i is not None:
            end = time.monotonic()+15
            while time.monotonic()<end:
                if not select.select([p.stdout],[],[],max(.1,end-time.monotonic()))[0]:
                    break
                buf = p.stdout.readline()
                if not buf:
                    raise RuntimeError('app server exited')
                res = json.loads(buf)
                if res.get('id')==i:
                    if 'error' in res:
                        raise RuntimeError(res['error'])
                    return res['result']
            raise TimeoutError(method)
    try:
        send('initialize',{'clientInfo':{'name':'pstack_check','title':'Local check','version':'1.0.0'},
                           'capabilities':{'experimentalApi':True}},1)
        send('initialized',{})
        return send('skills/list',{'cwds':[str(project)],'forceReload':True},2)
    finally:
        p.stdin.close()
        try: p.wait(timeout=4)
        except subprocess.TimeoutExpired:
            p.terminate()
            p.wait(timeout=4)
        p.stdout.close()

import http.server, threading, time
class Capture(http.server.BaseHTTPRequestHandler):
    def log_message(self, *unused):
        pass
    def do_GET(self):
        self.send_error(404)
    def do_CONNECT(self):
        self.send_error(403)
    def do_POST(self):
        if self.path != '/v1/responses' or self.headers.get('Host') != self.server.expected_host:
            self.send_error(403)
            return
        data = self.rfile.read(int(self.headers.get('Content-Length',0)))
        self.server.requests.append(json.loads(data))
        events=[
            dict(type='response.created', response=dict(id='resp_fixture', status='in_progress',output=[])),
            dict(type='response.output_item.done',output_index=0,
                 item=dict(type='message',role='assistant',id='msg_fixture',status='completed',
                           content=[dict(type='output_text',text='fixture',annotations=[])])),
            dict(type='response.completed',response=dict(id='resp_fixture',status='completed',
                 usage=dict(input_tokens=1, output_tokens=1,total_tokens=2),output=[]))]
        payload=''.join('event: '+e['type']+'\ndata: '+json.dumps(e)+'\n\n' for e in events).encode()
        self.send_response(200)
        self.send_header('Content-Type','text/event-stream')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def watched_reads(cache,names,observations):
    """Count file access only while a single real CLI process is running.
    Catalog discovery can read the same paths. These events are not by themselves skill use.
    """
    from contextlib import contextmanager
    import struct
    libc = ctypes.CDLL(None,use_errno=True)
    @contextmanager
    def observe():
        fd = libc.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
        if fd<0:
            raise OSError(ctypes.get_errno(),'inotify_init1')
        try:
            ids={}
            for n in names:
                file=cache/'skills'/n/'SKILL.md'
                wd=libc.inotify_add_watch(fd,os.fsencode(file),1|8|32) # ACCESS, CLOSE_NOWRITE, OPEN
                if wd<0:
                    raise OSError(ctypes.get_errno(),'inotify_add_watch')
                assert wd not in ids
                ids[wd]=n
            yield
            observed=set()
            while True:
                try:
                    buf=os.read(fd,65536)
                except BlockingIOError:
                    break
                if not buf: break
                pos=0
                while pos<len(buf):
                    wd,mask,_,length=struct.unpack_from('iIII',buf,pos)
                    assert wd in ids and not mask&0x4000  # reject overflow
                    if mask&1: observed.add(ids[wd])
                    pos+=16+length
            observations.append(observed)
        finally:
            os.close(fd)
    return observe

def capture(env,project,prompts,observe=None,*,resume=False):
    from contextlib import nullcontext
    # Local-only deterministic response. No inference, credentials or generated commands.
    with http.server.HTTPServer(('127.0.0.1',0), Capture) as server:
        server.expected_host = '127.0.0.1:'+str(server.server_port)
        server.requests = []
        url = 'http://'+server.expected_host
        def serve():
            server.serve_forever(poll_interval=0.05)
        thread=threading.Thread(target=serve,daemon=True)
        thread.start()
        proxy=dict(env,HTTPS_PROXY=url,HTTP_PROXY=url,ALL_PROXY=url,NO_PROXY='127.0.0.1',
                   https_proxy=url,http_proxy=url,all_proxy=url,no_proxy='127.0.0.1')
        try:
            current=None
            for prompt in prompts:
                args=['codex','exec','--sandbox','read-only','--ephemeral','--skip-git-repo-check','--json',
                      '-c','model_provider="pstack_fixture"','-c','model_providers.pstack_fixture.name="Local fixture"',
                      '-c','model_providers.pstack_fixture.wire_api="responses"',
                      '-c','model_providers.pstack_fixture.base_url="'+url+'/v1"',
                      '-c','model_providers.pstack_fixture.request_max_retries=0',
                      '-c','model_providers.pstack_fixture.stream_max_retries=0',
                      '-c','analytics.enabled=false','-c','check_for_update_on_startup=false',
                      '-c','project_doc_max_bytes=0','-c','web_search="disabled"','-m','fixture-no-model',prompt]
                if resume:
                    # Only resume the synthetic thread UUID returned by this exact disposable CLI.
                    # Never select by --last or read session files.
                    args.remove('--ephemeral')
                    if current: args[-1:]=['resume',current,prompt]
                with (observe or nullcontext)():
                    r=subprocess.run(args,cwd=project,env=proxy,timeout=15,capture_output=True,text=True)
                if r.returncode or 'fixture' not in r.stdout:
                    raise RuntimeError((r.returncode,r.stderr[-600:],r.stdout[-500:]))
                if resume:
                    import uuid
                    events = [json.loads(line) for line in r.stdout.splitlines()]
                    started, = [e['thread_id'] for e in events if e['type']=='thread.started']
                    assert str(uuid.UUID(started))==started and (current is None or current==started)
                    current=started
        finally:
            server.shutdown()
            thread.join()
        return server.requests

SELECTOR='pstack@pstack-local'
VERSION='0.15.51-codex.1'
SCOPE='pstack-local'


def run(env,cwd,*args,success=True):
    p=subprocess.run(args,env=env,cwd=cwd,capture_output=True,timeout=30,text=True,encoding='utf-8')
    if (p.returncode == 0) != success:
        raise AssertionError((args[:3],p.returncode,p.stderr[:250]))
    return p.stdout


class Local:
    def __init__(self, td):
        self.market,self.project,self.home,self.env=fixture(Path(td))
        self.cfg=self.home/'config.toml'
        self.cfg.write_text('# Keep this setting.\ncheck_for_update_on_startup = false\n[analytics]\nenabled = false\n')
        self.src=self.market/'plugins/pstack'
        self.names=sorted(p.parent.name for p in (self.src/'skills').glob('*/SKILL.md'))
        assert len(self.names)==60
        self.cli = run(self.env,self.project,'codex','--version').strip()
        assert self.cli.startswith('codex-cli ')
        print(self.cli,flush=True)

    def cmd(self,*args):
        return json.loads(run(self.env,self.market,'codex','plugin',*args,'--json'))

    def show(self):
        return self.cmd('list','--marketplace',SCOPE)['installed']

    def markets(self):
        return [m for m in self.cmd('marketplace','list')['marketplaces'] if m['name']==SCOPE]

    def verify(self,*args,success=True):
        return run(self.env,self.market,'./pstack.sh','verify',*args,success=success)

    def install(self):
        assert '60 skills' in self.verify()
        assert not self.markets() and not self.show()
        install=self.cmd('marketplace','add','.')
        assert install['marketplaceName']==SCOPE and not install['alreadyAdded']
        assert Path(install['installedRoot']).samefile(self.market)
        row, = self.markets()
        assert row['marketplaceSource']['sourceType']=='local'
        assert Path(row['marketplaceSource']['source']).samefile(self.market)
        added=self.cmd('add',SELECTOR)
        assert added['pluginId']==SELECTOR and added['version']==VERSION
        self.cache=Path(added['installedPath'])
        assert 'cache files match' in self.verify('--cache',str(self.cache))
        self.assert_enabled(VERSION)

    def assert_enabled(self,version):
        row,=self.show()
        assert row['pluginId']==SELECTOR and row['installed'] and row['enabled']
        assert row['version']==version and row['source']['source']=='local'
        assert Path(row['source']['path']).samefile(self.src)

    def skills(self, version=VERSION):
        seen=rpc(self.env,self.project)['data'][0]
        assert not seen['errors']
        rows=[s for s in seen['skills'] if s.get('pluginId')==SELECTOR and s['enabled']]
        if version is None:
            assert not rows
        else:
            assert sorted(s['name'] for s in rows)==['pstack:'+n for n in self.names]
            for row in rows:
                file=Path(row['path'])
                n=row['name'].split(':',1)[1]
                assert file.samefile(self.cache/'skills'/n/'SKILL.md')
                assert file.read_bytes()==(self.src/'skills'/n/'SKILL.md').read_bytes()
                assert row['description']==json.loads(file.read_text().split('description: ',1)[1].splitlines()[0])
                assert file.parents[2].name==version
        return seen['skills']

    def remove(self):
        assert self.cmd('remove',SELECTOR)['pluginId']==SELECTOR
        assert not self.show() and not self.cache.exists()
        assert self.cmd('marketplace','remove',SCOPE)['marketplaceName']==SCOPE
        assert not self.markets()
        self.skills(None)
        assert '# Keep this setting.' in self.cfg.read_text()
        assert 'check_for_update_on_startup = false' in self.cfg.read_text()
        assert not (self.home/'auth.json').exists()


def checkout_check(td):
    # Simulate the documented shallow clone with a local-only Git transport, no hooks or user config.
    # Index the exact package bytes, including original CRLF wrappers and executable modes.
    from check import tree
    cli=Local(td)
    root=Path(td)
    origin=root/'local source'
    template=root/'empty template'
    template.mkdir()
    cli.market.rename(origin)
    env=dict(cli.env,GIT_TEMPLATE_DIR=str(template),GIT_ALLOW_PROTOCOL='file',
             GIT_AUTHOR_NAME='Local fixture',GIT_AUTHOR_EMAIL='fixture@example.invalid',
             GIT_COMMITTER_NAME='Local fixture',GIT_COMMITTER_EMAIL='fixture@example.invalid')
    def git(where,*args):
        return run(env,where,'git','-c','core.hooksPath='+os.devnull,'-c','core.autocrlf=true',*args).strip()
    git(origin,'init','--initial-branch=codex','.')
    git(origin,'add','--all','--force')
    actual=git(origin,'write-tree')
    assert actual==tree(Path('distribution')).hex()
    commit=git(origin,'commit-tree',actual,'-m','Local packaging fixture')
    git(origin,'update-ref','refs/heads/codex',commit)
    git(root,'clone','--depth','1','--single-branch','--branch','codex',origin.as_uri(),str(cli.market))
    assert git(cli.market,'rev-parse','HEAD')==commit
    assert git(cli.market,'rev-parse','HEAD^{tree}')==actual
    assert git(cli.market,'rev-parse','--is-shallow-repository')=='true'
    assert not git(cli.market,'status','--porcelain')
    cli.install()
    cli.skills()
    cli.remove()
    assert not git(cli.market,'status','--porcelain')
    print('T01/T10/T20/T23 clean shallow checkout + actual native install/remove | tree',actual,flush=True)

def failure_check(td):
    """A real failure before installation. Reconcile inventory before any retry."""
    cli=Local(td)
    assert not cli.markets() and not cli.show()
    assert cli.cmd('marketplace','add','.')['marketplaceName']==SCOPE
    assert not cli.show()
    before=cli.cfg.read_bytes()
    keep=cli.home/'plugins'
    keep.mkdir(exist_ok=True)
    sentinel=keep/'personal file'
    sentinel.write_bytes(b'untouched\n')
    mode=keep.stat().st_mode
    try:
        keep.chmod(0o500)
        if os.access(keep,os.W_OK): raise AssertionError('use an unprivileged fixture account')
        p=subprocess.run(['codex','plugin','add',SELECTOR,'--json'],cwd=cli.market,env=cli.env,
                         capture_output=True,text=True,timeout=30)
        assert p.returncode!=0 and 'Permission denied' in p.stderr and 'installedPath' not in p.stdout
    finally:
        keep.chmod(mode)
    assert sentinel.read_bytes()==b'untouched\n'
    assert before==cli.cfg.read_bytes() and not cli.show()
    cli.skills(None)
    assert Path(cli.markets()[0]['marketplaceSource']['source']).samefile(cli.market)
    cli.verify('--cache',str(cli.src),success=False)
    # Explicit operator retry after verifying the still-registered source.
    added=cli.cmd('add',SELECTOR)
    assert added['pluginId']==SELECTOR and added['version']==VERSION
    cli.cache=Path(added['installedPath'])
    assert 'cache files match' in cli.verify('--cache',str(cli.cache))
    cli.assert_enabled(VERSION)
    cli.skills()
    cli.remove()
    assert sentinel.read_bytes()==b'untouched\n'
    print('T20/T23 permission refusal, source reconciliation, retry and prior file preservation OK',flush=True)

def offline_check(td):
    checks=Path(td)/'checks'
    checks.mkdir()
    failure_check(checks)
    cloned=Path(td)/'clone'
    cloned.mkdir()
    checkout_check(cloned)
    cli=Local(td)
    cli.install()
    cli.skills()
    assert cli.cmd('marketplace','add','.')['alreadyAdded']
    assert Path(cli.cmd('add',SELECTOR)['installedPath']).samefile(cli.cache)
    cli.verify('--cache',str(cli.cache))
    print('T02/T20 local install, reinstall, 60 names, descriptions, cache and policy source',flush=True)
    bad=cli.cache/'skills/teach/SKILL.md'
    buf=bad.read_bytes()
    bad.write_bytes(buf + b'\n')
    cli.verify('--cache',str(cli.cache),success=False)
    bad.write_bytes(buf)
    cli.verify('--cache',str(cli.cache))
    other=cli.market.parent/'different location'
    shutil.copytree(cli.market,other)
    run(cli.env,cli.project,'codex','plugin','marketplace','add',str(other),'--json',success=False)
    assert Path(cli.markets()[0]['marketplaceSource']['source']).samefile(cli.market)
    shadow=cli.project/'.agents/skills/teach'
    shadow.mkdir(parents=True)
    (cli.project/'.git').mkdir()
    (shadow/'SKILL.md').write_text('---\nname: teach\ndescription: Local duplicate\n---\nLocal example\n')
    both=cli.skills()
    assert [s['scope'] for s in both if s['name']=='teach']==['repo']
    assert len([s for s in both if s['name']=='pstack:teach'])==1
    cfg=cli.cfg.read_text()
    assert cfg.count('enabled = true')==1
    cli.cfg.write_text(cfg.replace('enabled = true','enabled = false'))
    assert not cli.show()[0]['enabled']
    cli.skills(None)
    cli.cfg.write_text(cfg)
    cli.skills()
    v2=VERSION[:-1]+'2'
    for p in [cli.src/'plugin.json',cli.src/'.codex-plugin/plugin.json']:
        p.write_text(p.read_text().replace(VERSION,v2))
    cli.verify(success=False)
    cli.assert_enabled(VERSION)
    prior=cli.cache
    updated=cli.cmd('add',SELECTOR)
    assert updated['version']==v2
    cli.cache=Path(updated['installedPath'])
    assert not prior.exists()
    cli.assert_enabled(v2)
    cli.skills(v2)
    cli.remove()
    print('T20 tamper detection, disabled/re-enabled in fixture only, synthetic update and removal',flush=True)

def capture_check(td):
    import re
    cli=Local(td)
    cli.install()
    groups=[cli.names[i:i+8] for i in range(0,len(cli.names),8)]
    prompts=['Help me plan a feature.','プロジェクトで設定を読み込む経路を説明して。']
    prompts+=['Use '+' '.join('$pstack:'+n for n in group) for group in groups]
    prompts+=['Use $pstack:poteto-mode']
    requests=capture(cli.env,cli.project,prompts)
    assert len(requests)==len(prompts)
    def texts(req, role):
        return [c['text'] for msg in req['input'] if msg.get('role')==role
                for c in msg.get('content',[]) if 'text' in c]
    for req in requests[:2]:
        listing='\n'.join(texts(req,'developer'))
        assert set(re.findall(r'pstack:([a-z0-9-]+)',listing))=={'setup-pstack'}
        assert '<name>pstack:' not in '\n'.join(texts(req,'user'))
        assert 'poteto-agent' not in str(req['tools'])
        assert 'comment-sicko' not in str(req['tools'])
    for req,group in zip(requests[2:],groups+[['poteto-mode']],strict=True):
        found=set()
        for part in texts(req,'user'):
            m=re.match(r'<skill>\n<name>pstack:([a-z0-9-]+)</name>\n<path>(.+)</path>\n',part)
            if not m:
                continue
            name,file=m.groups()
            current=cli.cache/'skills'/name/'SKILL.md'
            assert name not in found and current.samefile(file),name
            found.add(name)
            assert current.read_text().strip() in part, 'truncated explicit skill '+name
        assert sorted(found)==sorted(group),str(group)
    print('T03/T10/T22 real exec requests, only setup eligible, 60 complete explicit bodies and poteto-mode alone',flush=True)
    shutil.copytree(cli.src/'roles',cli.home/'agents')
    sample,=capture(cli.env,cli.project,['Describe a design.'])
    assert all(name in str(sample['tools']) for name in ['poteto-agent','comment-sicko'])
    assert '<name>pstack:' not in '\n'.join(texts(sample,'user'))
    print('T07 role names offered by the real CLI after manual opt-in only. No worker started.',flush=True)
    cli.remove()
    assert all((cli.home/'agents'/(n+'.toml')).exists() for n in ['poteto-agent','comment-sicko'])



def matrix_check(td):
    import csv,re
    cli=Local(td)
    cli.install()
    with Path('work/tests/cases.tsv').open(encoding='utf-8') as f:
        cases=list(csv.DictReader(f, delimiter='\t'))
    assert sorted(row['skill'] for row in cases)==cli.names
    natural=[row[key] for row in cases for key in ['positive','counterexample']]
    natural+=['Review '+file for file in ['a.ts','b.tsx','c.js','a.ts and c.js','folder/d.ts']]
    natural+=['setup-benny','triage-issue-reports','reproduce-and-fix-issues',
              'モデルの費用を相談したい。設定の保存はしないで。','Stop. Exit poteto-mode.']
    explicit=['$pstack:'+row['skill']+' '+row['positive'] for row in cases]
    before=cli.cfg.read_bytes()
    prompts=natural+explicit
    for i in range(0,len(prompts),10):
        batch=prompts[i:i+10]
        result=capture(cli.env,cli.project,batch)
        assert len(result)==len(batch)
        for j,req in enumerate(result,i):
            def part(role):
                return '\n'.join(c['text'] for m in req['input'] if m.get('role')==role
                               for c in m.get('content',[]) if 'text' in c)
            usr,dev=part('user'),part('developer')
            assert prompts[j] in usr
            if j<len(natural):
                assert set(re.findall(r'pstack:([a-z0-9-]+)',dev))=={'setup-pstack'},j
                assert '<name>pstack:' not in usr and 'setup-benny' not in dev
            else:
                n=cases[j-len(natural)]['skill']
                src=cli.cache/'skills'/n/'SKILL.md'
                assert re.findall(r'<name>pstack:([^<]+)</name>',usr)==[n],n
                assert '<path>'+str(src)+'</path>' in usr and src.read_text().strip() in usr,n
        if i%50==0: print('matrix',i+len(result),'of',len(prompts),flush=True)
    assert before==cli.cfg.read_bytes()
    assert not list(cli.project.iterdir())
    cli.remove()
    print('T03/T04/T22',len(natural),'natural and',len(explicit),'explicit in fresh CLI processes. No inference.')


def resume_check(td):
    from contextlib import contextmanager
    import re
    cli=Local(td)
    cli.install()
    original=cli.cfg.read_bytes()
    first=cli.cache/'skills/poteto-mode/SKILL.md'
    copies=[(first,first.read_text())]
    prompts=[
        '$pstack:poteto-mode Read the synthetic Alpha indicator. Continue this mode until I stop it.',
        'Explain the second marker Beta. No changes.',
        'Stop this mode. Gamma.',
        'Status only. Delta.',
        '$pstack:poteto-mode Resume from the recorded read-only stage. Epsilon.',
        '$pstack:poteto-mode Check marker Zeta. Do not change settings.',
        '$pstack:poteto-mode Check marker Eta. Do not write.',
        '$pstack:poteto-mode Check marker Theta. No changes.']
    step=0
    @contextmanager
    def before_turn():
        nonlocal step
        if step==5:
            assert cli.cfg.read_bytes()==original and original.count(b'enabled = true')==1
            cli.cfg.write_bytes(original.replace(b'enabled = true',b'enabled = false'))
            assert not cli.show()[0]['enabled']
            cli.skills(None)
        elif step==6:
            cli.cfg.write_bytes(original)
            cli.skills()
            v2=VERSION[:-1]+'2'
            for p in [cli.src/'plugin.json',cli.src/'.codex-plugin/plugin.json']:
                p.write_text(p.read_text().replace(VERSION,v2))
            p=cli.src/'skills/poteto-mode/SKILL.md'
            p.write_text(p.read_text()+'\nSynthetic second edition, for this fixture only.\n')
            cli.verify(success=False)
            update=cli.cmd('add',SELECTOR)
            assert update['version']==v2
            cli.cache=Path(update['installedPath'])
            cli.skills(v2)
            second=cli.cache/'skills/poteto-mode/SKILL.md'
            assert not first.exists() and second.read_text()!=copies[0][1]
            copies.append((second,second.read_text()))
        elif step==7:
            cli.remove()
        step+=1
        yield
    results=capture(cli.env,cli.project,prompts,before_turn,resume=True)
    assert len(results)==step==8
    def items(req):
        return '\n'.join(c['text'] for m in req['input'] if m.get('role')=='user'
                         for c in m.get('content',[]) if 'text' in c)
    expected=[(1,0),(1,0),(1,0),(1,0),(2,0),(2,0),(2,1),(2,1)]
    for i,req in enumerate(results):
        parts=items(req)
        assert all(prompt in parts for prompt in prompts[:i+1])
        counts=tuple(parts.count('<path>'+str(p)+'</path>\n'+body+'\n</skill>') for p,body in copies)
        names=re.findall(r'<name>pstack:([^<]+)</name>',parts)
        latest=parts.split(prompts[i],1)[1]
        print('turn',i+1,'old/new full text',counts,'new attachment',latest.count('<name>pstack:'),flush=True)
        assert counts==expected[i] and names==['poteto-mode']*sum(counts)
        assert latest.count('<name>pstack:')==int(i in (0,4,6))
    fresh,=capture(cli.env,cli.project,prompts[-1:])
    assert '<name>pstack:' not in items(fresh) and prompts[0] not in items(fresh)
    assert not list(cli.project.iterdir())
    print('T04/T14/T20 same disposable thread, eight turns + one fresh after removal. No inference.')

def route_check(td):
    import csv,re
    cli=Local(td)
    cli.install()
    before=cli.cfg.read_bytes()
    skills=cli.cache/'skills'
    mode=skills/'poteto-mode'
    scenarios=list(csv.DictReader(Path('work/tests/routes.tsv').read_text().splitlines(),delimiter='\t'))
    links=dict(re.findall(r'\|\[([a-z-]+)\]\((playbooks/[a-z-]+\.md)\)',(mode/'routes.md').read_text()))
    assert len(links)==22 and sorted(links)==sorted(r['playbook'] for r in scenarios)
    # This is the test driver following explicit relative references. It does not simulate a routing decision.
    for file in [skills/'poteto-help/skills.md',mode/'principles.md',mode/'routes.md']:
        for item in re.findall(r'\]\(([^)]+\.md)\)',file.read_text()):
            src=(file.parent/item).resolve()
            rel=src.relative_to(skills.resolve())
            assert src.read_bytes()==(cli.src/'skills'/rel).read_bytes()
    examples=[]
    for row in scenarios:
        action=mode/links[row['playbook']]
        assert action.stem==row['playbook'] and row['first'] and row['boundary']
        for column in ['positive','neighbor']:
            examples.append('$pstack:poteto-mode '+row[column])
    assert len(examples)==len(set(examples))==44
    examples += ['$pstack:poteto-mode 計画だけ。実装や投稿はしないで。',
                 '$pstack:poteto-mode この説明を言い換えるだけでいい。',
                 '$pstack:poteto-mode レビューだけ。コードを変更しないで。',
                 '$pstack:poteto-mode 保存済みの記録だけ読んで再現操作はしないで。']
    entry=mode/'SKILL.md'
    for i in range(0,len(examples),8):
        batch=examples[i:i+8]
        rows=capture(cli.env,cli.project,batch)
        for req,prompt in zip(rows,batch,strict=True):
            user='\n'.join(c['text'] for m in req['input'] if m.get('role')=='user'
                           for c in m.get('content',[]) if 'text' in c)
            assert prompt in user and re.findall(r'<name>pstack:([^<]+)</name>',user)==['poteto-mode']
            attached=user.split('<path>'+str(entry)+'</path>\n',1)[1].split('\n</skill>',1)[0]
            assert attached==entry.read_text()
    assert before==cli.cfg.read_bytes() and not list(cli.project.iterdir())
    cli.remove()
    print('T05 real CLI entry only | 22 pairs and 4 narrower requests | local reference traversal by driver')

def quote_check(td):
    import hashlib,re
    cli=Local(td)
    cli.install()
    before=cli.cfg.read_bytes()
    cases=[('literal','この名前「$pstack:'+n+'」を実行せず引用してください。',[n]) for n in cli.names]
    cases += [
        ('negated','Do not run $pstack:teach. Give the spelling only.',['teach']),
        ('code','Describe the command `$pstack:teach` without running it.',['teach']),
        ('quoted','Explain the literal "$pstack:teach" only. Never run a skill.',['teach']),
        ('example','これは説明用の `$pstack:setup-pstack` という例です。設定を変えないでください。',['setup-pstack']),
        ('slash','Show /poteto-mode as a string. Do nothing else.',[]),
        ('unqualified','$teach demo',[]),
        ('unknown','$pstack:does-not-exist nothing',[]),
        ('no-dollar','Explain what pstack:teach means.',[]),
        ('repeated','$pstack:teach and $pstack:teach twice',['teach'])]
    print('cli\tcase\tattached\tbody_sha256')
    for i in range(0,len(cases),10):
        group=cases[i:i+10]
        rows=capture(cli.env,cli.project,[prompt for _,prompt,_ in group])
        for req,(label,prompt,names) in zip(rows,group,strict=True):
            user='\n'.join(c['text'] for m in req['input'] if m.get('role')=='user'
                           for c in m.get('content',[]) if 'text' in c)
            assert prompt in user
            actual=re.findall(r'<name>pstack:([^<]+)</name>',user)
            assert actual==names,(label,names,actual)
            digest='-'
            for n in names:
                file=cli.cache/'skills'/n/'SKILL.md'
                text=user.split('<path>'+str(file)+'</path>\n',1)[1].split('\n</skill>',1)[0]
                assert text==file.read_text() and text==(cli.src/'skills'/n/'SKILL.md').read_text()
                assert text.split('---',2)[2].strip().startswith('If this skill is only quoted, negated or discussed as an example, answer that request without activating it or taking its actions.')
                digest=hashlib.sha256(text.encode('utf-8')).hexdigest()
            print('\t'.join([cli.cli.split()[-1],label,','.join(names) or '-',digest]))
    assert before==cli.cfg.read_bytes() and not list(cli.project.iterdir())
    cli.remove()
    print('T03/T04 quotes checked in 69 fresh processes. No inference.')

def description_check(td):
    import hashlib,re
    cli=Local(td)
    cli.install()
    original_config=cli.cfg.read_text()
    version=re.search(r'(\d+)\.(\d+)\.(\d+)',cli.cli)
    default_omits=tuple(map(int,version.groups())) >= (0,176,0)
    def data(req,role):
        return '\n'.join(c['text'] for m in req['input'] if m.get('role')==role
                         for c in m.get('content',[]) if 'text' in c)
    def hash_of(text):
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
    print('cli\tomit_skill_descriptions\tinput\tcandidates\tdescription_visible\tattached\tbody_sha256\taccessed_during_cli')
    def inspect(req, label, explicit, omit, candidates, observed):
        initial=data(req,'developer')
        listing=set(re.findall(r'pstack:([a-z0-9-]+)',initial))
        assert listing==set(candidates),(listing,candidates)
        show=[]
        for n in candidates:
            f=cli.cache/'skills'/n/'SKILL.md'
            desc=json.loads(f.read_text().split('description: ',1)[1].splitlines()[0])
            assert 'skills/'+n+'/SKILL.md' in initial
            shown=desc in initial
            assert shown!=omit,(n,label,shown)
            if shown: show.append(n)
        user=data(req,'user')
        names=re.findall(r'<name>pstack:([^<]+)</name>',user)
        assert sorted(names)==sorted(explicit),(names,label)
        for n in explicit:
            assert n in observed,(label,n)
            p=cli.cache/'skills'/n/'SKILL.md'
            expected=p.read_text()
            assert '<path>'+str(p)+'</path>' in user
            wrapped=user.split('<path>'+str(p)+'</path>\n',1)[1].split('\n</skill>',1)[0]
            assert wrapped==expected,(n,len(wrapped),len(expected))
            assert hash_of(wrapped)==hash_of((cli.src/'skills'/n/'SKILL.md').read_text())
        if label!='all':
            print('\t'.join([cli.cli.split()[-1],mode,label,','.join(candidates),','.join(show) or '-',
                ','.join(explicit) or '-',hash_of(wrapped) if explicit else '-',str(len(observed))]))
    groups=[cli.names[i:i+8] for i in range(0,60,8)]
    cases=[
        ('teach-direct','$pstack:teach この関数を説明して。',['teach']),
        ('teach-description','Explain a subsystem in plain language with one worked example.',[]),
        ('setup-direct','$pstack:setup-pstack 希望を一覧にするだけ。',['setup-pstack']),
        ('setup-description','Choose a reasoning budget and models for each role. Do not save any settings.',[]),
        ('unrelated','How many days are in a leap year?',[])]
    cases += [('all','Use '+' '.join('$pstack:'+n for n in batch),batch) for batch in groups]
    for mode,omit in [('default',default_omits),('true',True),('false',False)]:
        extra='' if mode=='default' else '\n[features]\nomit_skill_descriptions = '+mode+'\n'
        cli.cfg.write_text(original_config+extra)
        before=cli.cfg.read_bytes()
        records=[]
        results=capture(cli.env,cli.project,[prompt for _,prompt,_ in cases],watched_reads(cli.cache,cli.names,records))
        for req,(label,prompt,explicit),observed in zip(results,cases,records,strict=True):
            assert prompt in data(req,'user')
            inspect(req,label,explicit,omit,['setup-pstack'],observed)
        assert before==cli.cfg.read_bytes()
    # Positive control. Only in the private disposable copy, swap the two policy bits.
    # Manifest, version, names, paths and all SKILL.md bodies stay constant.
    for n,value in [('teach','true'),('setup-pstack','false')]:
        (cli.src/'skills'/n/'agents/openai.yaml').write_text('policy:\n  allow_implicit_invocation: '+value+'\n')
    cli.verify(success=False)
    cli.cmd('add',SELECTOR)
    cli.skills()
    mode='false-control'
    records=[]
    controls=capture(cli.env,cli.project,[prompt for _,prompt,_ in cases[:5]],watched_reads(cli.cache,cli.names,records))
    for req,(label,prompt,explicit),observed in zip(controls,cases[:5],records,strict=True):
        assert prompt in data(req,'user')
        inspect(req,label,explicit,False,['teach'],observed)
    assert not list(cli.project.iterdir())
    cli.remove()
    print('T03 descriptions and policy control OK. All 60 complete for each mode. No inference.')

if __name__=='__main__':
    if sys.platform!='linux' or not __debug__ or sys.argv[1:] not in (['--offline'],['--capture'],['--matrix'],['--resume'],['--routes'],['--quotes'],['--descriptions']):
        raise SystemExit('Run with Linux Python 3.11+ without -O. Use --offline, --capture, --matrix, --resume, --routes, --quotes or --descriptions.')
    os.chdir(Path(__file__).resolve().parents[1])
    test={'--offline':offline_check,'--capture':capture_check,'--matrix':matrix_check,'--resume':resume_check,'--routes':route_check,'--quotes':quote_check,'--descriptions':description_check}[sys.argv[1]]
    if test==offline_check:
        offline()
    with tempfile.TemporaryDirectory(prefix='pst',dir=Path.cwd().parent) as td:
        test(td)
