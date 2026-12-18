"""The acceptance report must map every item in the existing plan and identify its evidence."""
import re
import unittest

from check import ROOT, read


def rows(rel,pattern):
    lines=read(ROOT/rel).splitlines()
    return [line for line in lines if re.match(pattern,line)]


class Reporting(unittest.TestCase):
    def test_full_acceptance_map(self):
        for key,expected,cols in [('ABC',38,5),('T',23,6)]:
            pattern=r'^\|(['+key+r']\d+)\|'
            controls=rows('work/plans.md',pattern)
            tested=rows('work/verification.md',pattern)
            self.assertEqual(len(controls),expected)
            self.assertEqual(len(tested),expected)
            names=lambda records: [row.split('|')[1] for row in records]
            self.assertEqual(names(controls),names(tested))
            self.assertEqual(len(set(names(tested))),expected)
            for row in tested:
                self.assertEqual(len(row.split('|')),cols,row)
                self.assertTrue(all(column.strip() for column in row.split('|')[1:-1]),row)
                if key=='ABC': self.assertRegex(row,r'\bT[0-2]\d\b')
        for file in (ROOT/'work').glob('*.md'):
            for link in re.findall(r'\]\(([^) ]+)\)',read(file)):
                if link.startswith(('https://','http://','#')): continue
                target=(file.parent/link.split('#')[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.exists(),(file,link))
