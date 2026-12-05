"""Arithmetic checks with explicit, non-benchmark fixtures; the grader uses only actual model receipts."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import grade_budget as budget


class BudgetTests(unittest.TestCase):
    def test_recovered_format_versus_changed_decision(self):
        model='deepseek-ai/DeepSeek-V4.1-Flash-1017'
        low={'own5':['invalid','accept','decline'],'matched5':['accept','decline','decline'],'none':['invalid','decline','accept']}
        high={'own5':['accept','decline','accept'],'matched5':['accept','accept','invalid'],'none':['invalid','decline','accept']}
        with TemporaryDirectory() as temp:
            folder=Path(temp)
            for cap,arm_actions in [(1024,low),(4096,high)]:
                path=folder/f'cap{cap}'
                (path/'locked_predictions').mkdir(parents=True)
                (path/'results.json').write_text(json.dumps(dict(bootstrap_draws=2000,bootstrap_seed=24306)))
                records=[]
                totals=[]
                for arm,actions in arm_actions.items():
                    for i,action in enumerate(actions):
                        rid=arm+str(i)
                        totals.append(dict(case=str(i),request=rid,seller=str(i),stratum='standard',condition=arm,
                            model=model,ask=100,offer=80,actual='accept',actual_counter='',predicted=action,
                            predicted_counter='',correct=int(action=='accept')))
                        finish='length' if action=='invalid' else 'stop'
                        records.append(dict(request=rid,provider_body=json.dumps({'choices':[dict(finish_reason=finish)]})))
                with (path/'case_scores.csv').open('w',newline='') as f:
                    writer=csv.DictWriter(f,fieldnames=totals[0].keys()); writer.writeheader();writer.writerows(totals)
                (path/'locked_predictions/deepseek.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
            d=budget.compare(folder,model)
            own=d['conditions']['own5']
            self.assertAlmostEqual(own['strict_accuracy_delta']['difference_pp'],100/3)
            self.assertEqual(own['output_changes']['new_valid_and_correct'],1)
            self.assertEqual(own['output_changes']['correctness_losses_both_valid'],1)
            self.assertEqual(own['gain_on_same_valid_offers']['difference_pp'],0)
            self.assertAlmostEqual(d['change_in_own_minus_matched_gain_pp']['difference_pp'],0)
            self.assertEqual(d['conditions']['matched5']['output_changes']['valid_to_invalid'],1)
            self.assertEqual(d['conditions']['none']['caps']['1024']['invalid_finish_reasons']['length'],1)
            self.assertIn('1,024-token run',budget.report(d))


if __name__=='__main__':
    unittest.main()
