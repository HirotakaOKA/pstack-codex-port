import json
import re
import subprocess
import tomllib
import unittest

from check import UP, PLUGIN, read

SK = PLUGIN / 'skills'
MODE = SK / 'poteto-mode'
SETUP = SK / 'setup-pstack'
MENU = json.loads(read(SETUP / 'models.md').split('```json')[1].split('```')[0])
ROLES = MENU['choose']


def run(req, status=0):
    p = subprocess.run(['node', str(SETUP / 'models.mjs'), '-'], input=json.dumps(req),
                       text=True, encoding='utf-8', capture_output=True, timeout=10)
    if p.returncode != status:
        raise AssertionError((p.returncode, p.stderr, p.stdout[:400]))
    return json.loads(p.stdout) if status <= 1 else p.stderr


class Roles(unittest.TestCase):
    def test_T05_routes(self):
        ref = UP / 'skills/poteto-mode/playbooks'
        routes = re.findall(r'^\|\[([^]]+)\]\(playbooks/([^)]+)\)\|([^|]+)\|([^|]+)\|$', read(MODE / 'routes.md'), re.M)
        self.assertEqual(len(routes), 22)
        self.assertEqual({r[1] for r in routes}, {f.name for f in ref.glob('*.md')})
        for name, file, example, adjacent in routes:
            self.assertEqual(name + '.md', file)
            self.assertNotEqual(example, adjacent)
            source = read(ref / file)
            target = read(MODE / 'playbooks' / file)
            self.assertEqual(source.splitlines()[0], target.splitlines()[0])
            steps = lambda s: re.findall(r'^(\d+)\. ', s, re.M)
            self.assertEqual(steps(source), steps(target), file)
        for n, words in {'trace-forensics': ["don't re-run"], 'investigation': ['read-only'],
                         'multi-phase-plan': ['Do not implement'], 'pause-safely': ['Stop all watchers'],
                         'session-pickup': ['Do not resend'], 'autopilot-stack': ['do not merge','nobody pushes'],
                         'autopilot-full': ['zero-writes order'], 'babysit': ['never authorizes merging'],
                         'eval': ['unverified', 'preregister'], 'visual-parity': ['nonzero diff']}.items():
            for word in words:
                self.assertIn(word, read(MODE / 'playbooks' / (n + '.md')), n)

    def test_T06_alias_table_is_stable(self):
        for budget, goal, worker in [('large','xhigh','high'), ('medium','high','medium'), ('small','medium','low')]:
            a = run(dict(MENU, budget=budget))
            self.assertEqual(len(a['table']['roles']), 9)
            self.assertEqual(a['table']['roles'], ROLES)
            self.assertEqual(a['targets']['bug-fix'], goal)
            self.assertEqual(a['targets']['swarm workers'], worker)
            self.assertIsNone(a['judge'])
            self.assertEqual(a, run({'current':a['table']}))
        self.assertFalse(run({}, 1)['ready'])
        self.assertIn('budget', run({'budget':'unlimited'}, 2))
        self.assertIn('role', run({'choose':{'other':['auto']}}, 2))
        self.assertIn('seat count', run({'choose':{'bug-fix':['auto','auto']}}, 2))
        self.assertIn('model id', run({'available':[{'id':'secret value'}]}, 2))

    def test_T06_migration_and_dropped_roles(self):
        legacy = ('# budget: unlimited\nbug-fix: grok-old\narchitect runners: custom\n'
                  'arena runners: claude-opus-b, grok-old\n'
                  'arena cross-judge pool: claude-fable-a, claude-opus-b, gemini-4-old\n')
        a = run({'legacy':legacy}, 1)
        self.assertEqual(a['table']['budget'], 'large')
        self.assertEqual(a['dropped'], ['architect runners'])
        self.assertEqual(len(a['changes']), 3)
        self.assertEqual(len(a['table']['roles']['arena cross-judge pool']), 2)
        self.assertNotIn('grok-old', str(a['needed']))
        b = run({'legacy':'# defaults: 2\nbug-fix: grok-old\ninterrogate reviewers: gemini-4-neon-high\n'}, 1)
        self.assertIn('grok-old', str(b['needed']))
        self.assertIn('gemini-4-neon-xhigh', str(b['needed']))
        c = run({'legacy':'# defaults: 3\narena runners: gemini-4-neon-medium\n'}, 1)
        self.assertIn('gemini-4-neon-medium', str(c['needed']))

    def test_T06_T08_judgment_and_effort(self):
        models = [dict(id=k, vendor=v, effort=e, family=f) for k,v,e,f in [
            ('A','one','xhigh','A'), ('B','one','medium','A'), ('C','two','medium','C')]]
        choices = {**ROLES, 'bug-fix':['A'], 'arena cross-judge pool':['auto','B','C']}
        req = dict(budget='medium', available=models, choose=choices, parentVendor='one')
        a = run(req)
        self.assertEqual(a['table']['roles']['bug-fix'], ['B'])
        self.assertEqual(a['judge'], 'C')
        self.assertIsNone(run(dict(req, parentVendor='unknown'))['judge'])
        req['choose']['arena cross-judge pool'] = ['auto','B']
        self.assertIsNone(run(req)['judge'])
        req['choose']['bug-fix'] = ['missing']
        self.assertEqual(run(req, 1)['needed'][0]['requested'], 'missing')

    def test_T07_roles(self):
        roles = {p.stem:tomllib.loads(read(p)) for p in (PLUGIN / 'roles').glob('*.toml')}
        self.assertEqual(set(roles), {'comment-sicko', 'poteto-agent'})
        for name, obj in roles.items():
            self.assertEqual(set(obj), {'name','description','developer_instructions'})
            self.assertEqual(obj['name'], name)
            self.assertIn('worker.md', obj['developer_instructions'])
        self.assertIn('MUST KILL', roles['comment-sicko']['developer_instructions'])
        self.assertIn('legal', roles['comment-sicko']['developer_instructions'])
        self.assertIn('Read <path>/worker.md before anything else.', read(MODE / 'SKILL.md'))
        self.assertIn('Read <path>/worker.md before anything else.', read(MODE / 'delegation.md'))
        self.assertIn('report BLOCKED', read(MODE / 'worker.md'))
        self.assertIn('read-only', read(MODE / 'delegation.md'))
        self.assertIn('Below two outputs', read(SK / 'arena/SKILL.md'))
        self.assertIn('respawn that worker once', read(SK / 'swarm/SKILL.md'))
        self.assertIn('Do not apply fixes', read(SK / 'interrogate/SKILL.md'))

    def test_T06_native_efforts_and_rejection(self):
        m=dict(id='local-demo',family='demo',vendor='example',efforts=['low','medium','high','xhigh'])
        choices={**ROLES,'bug-fix':['local-demo'],'swarm workers':['local-demo']}
        want=dict(available=[m],budget='medium',choose=choices)
        response=run(want)
        self.assertEqual(response['table']['efforts']['bug-fix'],['high'])
        self.assertEqual(response['table']['efforts']['swarm workers'],['medium'])
        self.assertEqual(response,run(dict(available=[m],current=response['table'])))
        self.assertFalse(run(dict(want,denied=['local-demo']),1)['ready'])
        fallback=dict(m,id='alternate',efforts=['medium'])
        switched=run(dict(want,available=[m,fallback],denied=['local-demo']))
        self.assertEqual(switched['table']['roles']['bug-fix'],['alternate'])
        self.assertEqual(switched['changes'][0]['reason'],'denied')
        self.assertIn('effort',run(dict(want,available=[dict(m,effort='high')]),2))
        self.assertIn('effort',run(dict(want,available=[dict(m,efforts=['max'])]),2))
        self.assertIn('legacy defaults',run({'legacy':'# defaults: 22\n'},2))
        old=run({'legacy':'judgment and prose: grok-old\n'},1)
        self.assertIn('grok-old',str(old['needed']))
        self.assertFalse(old['changes'])

    def test_T06_panel_efforts(self):
        available=[]
        tiers=['low','medium','high','xhigh']
        for prefix,vendor,family in [('claude-fable-5-2','anthropic','claude-fable'),
                ('claude-opus-5-5','anthropic','claude'),('gemini-4-neon','google','gemini')]:
            for level in tiers:
                slug=prefix+'-'+level+('-fast' if family=='claude' else '')
                available.append(dict(id=slug,vendor=vendor,effort=level,family=family))
        for delta,budget in enumerate(['large','medium','small']):
            result=run(dict(available=available,budget=budget,parentVendor='Anthropic'))
            a=tiers[2-delta]
            b=tiers[3-delta]
            panel=['claude-fable-5-2-'+a,'claude-opus-5-5-'+a+'-fast','gemini-4-neon-'+b]
            for role in ['arena runners','interrogate reviewers']:
                self.assertEqual(result['table']['roles'][role],panel)
                self.assertEqual(result['table']['efforts'][role],[a,a,b])
                self.assertEqual(result['targets'][role],[a,a,b])
            self.assertEqual(result['table']['roles']['arena cross-judge pool'],panel[1:])
            self.assertEqual(result['judge'],panel[-1])
            again=run(dict(current=result['table'],available=available,parentVendor='Anthropic'))
            self.assertEqual(again['table'],result['table'])
        for invalid in ['claude-opus-5-5-high','claude-fable-5-2-high-fast','gemini-4-neon-medium-fast']:
            run({'available':[dict(id=invalid,family='fixture',vendor='fixture',effort='medium')]},2)

    def test_T08_provider_aliases_and_unknowns(self):
        for parent,vendor in [('Anthropic','UNKNOWN'),('UNKNOWN','anthropic'),('anthropic','Claude'),
                ('CLAUDE','Fable'),('Google','Gemini'),('OpenAI','GPT'),('unspecified','two')]:
            m=dict(id='judge-model',vendor=vendor,effort='high',family='fixture')
            choice={**ROLES,'arena cross-judge pool':['judge-model']}
            self.assertIsNone(run(dict(parentVendor=parent,available=[m],choose=choice))['judge'])
        wrong=dict(id='claude-fable-5-2-high',family='claude-fable',vendor='other',effort='high')
        choice={**ROLES,'arena cross-judge pool':[wrong['id']]}
        self.assertIsNone(run(dict(parentVendor='Anthropic',available=[wrong],choose=choice))['judge'])
