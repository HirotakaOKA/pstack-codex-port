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
