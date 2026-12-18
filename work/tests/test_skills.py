from pathlib import Path
import csv
import json
import re
import unittest
from check import UP, PLUGIN, DIST, read


class Skills(unittest.TestCase):
    def test_T02_T03_T22_catalog(self):
        source = {p.parent.name:p for p in (UP / 'skills').glob('*/SKILL.md')}
        port = {p.parent.name:p for p in (PLUGIN / 'skills').glob('*/SKILL.md')}
        cases = list(csv.DictReader(read(Path(__file__).with_name('cases.tsv')).splitlines(), delimiter='\t'))
        self.assertEqual(len(cases), 60)
        self.assertEqual(port.keys(), source.keys())
        self.assertEqual({c['skill'] for c in cases}, source.keys())
        self.assertEqual(sum(k.startswith('principle-') for k in port), 24)
        for case in cases:
            n = case['skill']
            self.assertTrue(case['positive'] and case['counterexample'])
            self.assertNotEqual(case['positive'], case['counterexample'])
            req = read(source[n]).split('---',2)[2].strip()
            skill = read(port[n]).split('---',2)[2].strip()
            prefix = 'If this skill is only quoted, negated or discussed as an example, answer that request without activating it or taking its actions.' + '\n\n'
            self.assertTrue(skill.startswith(prefix),n)
            skill=skill[len(prefix):]
            if n.startswith('principle-') and n not in ('principle-never-block-on-the-human','principle-guard-the-context-window'):
                self.assertEqual(req,skill,n)
            if n not in ('poteto-help','make-bot-ui','setup-pstack','statechart'):
                numbered = lambda s: re.findall(r'^(?:###? )?(\d+)\. ', s, re.M)
                self.assertEqual(numbered(req), numbered(skill), n)
            self.assertNotIn('disable-model-invocation:', skill)
            self.assertNotIn('~/.cursor',skill)
            self.assertNotIn('agent-transcripts/',skill)
            for name in re.findall(r'\$pstack:([a-z0-9-]+)',skill):
                self.assertIn(name,port)

    def test_T04_scoped_mode(self):
        mode = read(PLUGIN / 'skills/poteto-mode/SKILL.md')
        self.assertIn('On exit, stop',mode)
        self.assertIn('explicitly chooses',mode)
        ts = read(PLUGIN / 'skills/typescript-best-practices/SKILL.md')
        self.assertIn('**/*.ts`',ts)
        self.assertIn('**/*.tsx`',ts)
        self.assertIn('Do not auto-activate',ts)

    def test_T09_links_and_services(self):
        for p in DIST.rglob('*'):
            self.assertFalse(p.is_symlink())
            self.assertNotIn(p.name, ['hooks.json','mcp.json','.mcp.json','.app.json','AGENTS.md','config.toml'])
            if p.suffix != '.md':
                continue
            for link in re.findall(r'\]\(([^) ]+)\)',read(p)):
                if link.startswith(('https://','http://','#')):
                    continue
                resolved=(p.parent/link.split('#')[0]).resolve()
                self.assertTrue(resolved.is_relative_to(DIST.resolve()),p)
                self.assertTrue(resolved.exists(),(p,link))
        self.assertIn('never a permission grant',read(PLUGIN/'usage.md'))

    def test_T19_T21_limits(self):
        for file, tokens in [
            ('ketchup/SKILL.md', ['read-only']),
            ('ketchup-video/SKILL.md', ['10', 'subtitle']),
            ('poteto-mode/playbooks/eval.md',['unverified','blinded','k >= 2']),
            ('poteto-mode/playbooks/visual-parity.md',['nonzero diff','No baseline']),
            ('no-prose/SKILL.md',['blinded','leakage']),
            ('recall/SKILL.md',['last 7 days','Do not open private session stores']),
            ('reflect/SKILL.md',['wait for approval'])]:
            for t in tokens:
                self.assertIn(t.lower(),read(PLUGIN / 'skills' / file).lower(),file)

    def test_T02_T05_all_skill_and_principle_paths(self):
        root=PLUGIN/'skills'
        mode=root/'poteto-mode'
        expected={p.parent.name for p in root.glob('*/SKILL.md')}
        principles={n for n in expected if n.startswith('principle-')}
        index=read(mode/'principles.md')
        links=re.findall(r'\[(principle-[a-z-]+)\]\(\.\./([a-z-]+)/SKILL\.md\)',index)
        self.assertCountEqual(links,[(n,n) for n in principles])
        guide=read(root/'poteto-help/skills.md')
        entries=re.findall(r'\[\`\$pstack:([a-z0-9-]+)\`\]\(\.\./([a-z0-9-]+)/SKILL\.md\)',guide)
        self.assertCountEqual(entries,[(n,n) for n in expected-principles])
        for p in root.rglob('*.md'):
            if p.parent.name in principles: continue
            body=read(p)
            for short in re.findall(r'\*\*([a-z0-9-]+)\*\*',body):
                self.assertFalse(short in principles or 'principle-'+short in principles,(p,short))
            for label,link in re.findall(r'\[(principle-[a-z-]+)\]\(([^)]+)\)',body):
                self.assertIn(label,principles)
                self.assertEqual((p.parent/link).resolve(),(root/label/'SKILL.md').resolve())
            if p.parent.name=='playbooks':
                self.assertNotIn('`playbooks/',body)
        self.assertIn('--stack-prs N,N --timeout SECONDS',read(mode/'playbooks/shipping.md'))

    def test_T07_T09_T14_T21_T22_holds_and_protected_text(self):
        root=PLUGIN/'skills'
        def contract(rel,*messages):
            text=read(root/rel).lower()
            for message in messages:
                self.assertIn(message.lower(),text,(rel,message))
        contract('no-comments/SKILL.md','Without approval, keep','without edits and stop','protected directives')
        contract('no-prose/SKILL.md','without writing','until an approved replacement','pre-registered prune rule',
                 'concise unencodable operational or policy guardrails','zero prose survives','leakage')
        contract('poteto-mode/playbooks/eval.md','swap A/B order','count order flips as ties','preregister','unverified')
        contract('poteto-mode/playbooks/pause-safely.md','Start nothing new','Stop all watchers','pending operations')
        contract('poteto-mode/playbooks/session-pickup.md','Do not resend','actual outcomes','current SHA')
        contract('automate-me/SKILL.md','redacted inputs','explicit permission','otherwise offer numbered choices')
        self.assertNotIn('allow_multiple:',read(root/'automate-me/SKILL.md'))
        for n in ['unslop','technical-writing']:
            contract(n+'/SKILL.md','verbatim','code','legal','Japanese','uncertainty')

    def test_T05_routing_fixtures(self):
        cases=list(csv.DictReader(read(Path(__file__).with_name('routes.tsv')).splitlines(), delimiter='\t'))
        ref=UP/'skills/poteto-mode/playbooks'
        self.assertCountEqual([p.stem for p in ref.glob('*.md')],[c['playbook'] for c in cases])
        self.assertEqual(len(cases),22)
        self.assertEqual(len({row[key] for key in ['positive','neighbor'] for row in cases}),44)
        for row in cases:
            self.assertTrue(row['first'] and row['boundary'])
            self.assertIn('['+row['playbook']+']',read(PLUGIN/'skills/poteto-mode/routes.md'))

    def test_T03_T04_recorded_hashes_match_delivery(self):
        import hashlib
        def table(file):
            return list(csv.DictReader(read(Path(__file__).with_name(file)).splitlines(),delimiter='\t'))
        quoted=table('quote-evidence.tsv')
        cases=table('call-evidence.tsv')
        self.assertEqual((len(quoted),len(cases)),(69,20))
        names={s.parent.name:hashlib.sha256(s.read_bytes()).hexdigest() for s in (PLUGIN/'skills').glob('*/SKILL.md')}
        self.assertCountEqual([r['attached'] for r in quoted if r['case']=='literal'],names.keys())
        for row in [*quoted,*cases]:
            self.assertEqual(row['cli'],'0.172.0-alpha.2')
            self.assertEqual(row['body_sha256'],'-' if row['attached']=='-' else names[row['attached']])
        for r in cases:
            self.assertEqual(r['candidates'],'teach' if r['omit_skill_descriptions']=='false-control' else 'setup-pstack')
            self.assertEqual(r['description_visible'],'-' if r['omit_skill_descriptions']=='true' else r['candidates'])
            self.assertEqual(r['accessed_during_cli'],'60')
