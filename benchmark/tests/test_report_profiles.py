"""Exercise serving-profile separation using small, synthetic source proofs."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import format_comparison
import status_page
from analysis import digest


MODEL = 'deepseek-ai/DeepSeek-V4.1-Flash-1017'


def report(folder, profile, action):
    folder.mkdir(parents=True)
    base = (Path('runs/format-repair/test') / profile) if profile else Path('runs/hosted')
    arms = format_comparison.format_lane.ARMS
    correct = int(action == 'accept')
    summary = dict(offers=1, models={MODEL: dict(arms={a: {'correct':correct} for a in arms},
        paired={'own5_minus_matched5':{'difference_pp':0,'bootstrap_95_pp':[0,0]}})})
    diagnostic = dict(models={MODEL:{'arms':{a:{'valid':1} for a in arms}}})
    for name, data in [('results.json', summary), ('output_diagnostics.json', diagnostic)]:
        (folder / name).write_text(json.dumps(data))
    with (folder / 'case_scores.csv').open('w', newline='') as file:
        rows = [dict(model=MODEL, case='case', seller='seller', condition=arm, stratum='standard', request=arm,
                     actual='accept', actual_counter='', offer=70, ask=100, correct=correct, predicted=action)
                for arm in arms]
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    proof = dict(cohort='stage20', models={MODEL:{'sources':[
        {'path':str(base / 'deepseek/deadline/stage20-0000/predictions.jsonl')}]}},
        outputs_sha256={p.name:digest(p) for p in folder.iterdir()})
    (folder / 'source_proof.json').write_text(json.dumps(proof))


class ReportProfiles(unittest.TestCase):
    def test_each_corrected_profile_compares_only_its_own_receipts(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            runs = root / 'runs'
            repaired = runs / 'format-repair'
            report(runs / 'deadline/six_stage20_results', None, 'decline')
            direct = repaired / 'results/direct/five_direct_stage20_results'
            report(direct, 'direct', 'accept')
            report(repaired / 'results/reasoning/six_stage20_results', 'reasoning', 'decline')
            select = {'direct3':'direct', 'all':'reasoning'}
            with patch.object(format_comparison.hosted, 'RUNS', runs), \
                 patch.object(format_comparison.format_lane, 'selected', side_effect=select.get):
                format_comparison.main()
            for profile, expected in [('direct', 1), ('reasoning', 0)]:
                data = json.loads((repaired / 'comparison' / profile / 'results.json').read_text())
                self.assertEqual(data['stage20/deepseek']['arms']['own5']['corrected_correct'], expected)
            with patch.object(status_page, 'ROOT', root):
                status_page.main()
            contents = (root/'RESULTS.md').read_text()
            before, after = contents.split('## Fallback')
            self.assertIn('five_direct_stage20_results', before)
            self.assertNotIn('results/reasoning', before)
            self.assertIn('results/reasoning/six_stage20_results', after)
            self.assertNotIn('results/direct', after)
            with self.assertRaisesRegex(ValueError, 'Unexpected serving route'):
                format_comparison.read_summary(direct, 'reasoning')


if __name__ == '__main__':
    unittest.main()
