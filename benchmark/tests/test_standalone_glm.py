"""Offline GLM qualification and cohort separation with explicit mock provider responses."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import standalone_glm as glm
from infer import body, packed, sha
from predict import prompt


def simulated_development(folder, profile, cards, invalid=0):
    folder.mkdir(parents=True)
    hashes = [(c['request'],sha(prompt(c))) for c in cards]
    mode, cap = glm.OPTIONS[profile]
    settings = dict(provider='modal',model=glm.MODEL,endpoint=glm.ENDPOINT,api='chat',temperature=0,
                    effort=None,json_object=False,output_mode=mode,max_output_tokens=cap,
                    prompt_set_sha256=sha(packed(hashes)))
    (folder/'settings.json').write_text(packed(settings))
    records = []
    for i,c in enumerate(cards):
        raw = 'malformed' if i < invalid else '{"action":"accept","counter_price":null}'
        req = body(settings,prompt(c))
        if profile == 'direct32768':
            assert req['chat_template_kwargs'] == {'enable_thinking':False, 'thinking':False}
        msg = dict(content=raw,reasoning_content='Example reasoning')
        envelope = dict(model=glm.MODEL,choices=[dict(message=msg,finish_reason='length' if i < invalid else 'stop')])
        records.append(dict(request=c['request'], model=glm.MODEL, returned_model=glm.MODEL, raw=raw, http=200,
                    sent_body_sha256=sha(packed(req)),kind='invalid' if i < invalid else 'valid',
                    config_sha256=sha(packed(settings)),prompt_sha256=sha(prompt(c)),provider_body=packed(envelope)))
    (folder/'predictions.jsonl').write_text(''.join(packed(r)+'\n' for r in records))


class StandaloneGLM(unittest.TestCase):
    def test_replayed_threshold_and_guard_against_changed_payload(self):
        cards, assignments = glm.format_lane.sample_dev()
        with TemporaryDirectory() as temp:
            root = Path(temp)
            first = root/'original'
            second = root/'extension'
            simulated_development(first,'reasoning16384',cards,2)
            simulated_development(second,'direct32768',cards,1)
            (root/'plan.json').write_text(packed(glm.design()))
            with patch.object(glm,'BASE',root), patch.object(glm,'ORIGINAL_DEV',first), \
                 patch.object(glm,'LONG_DEV',second), patch.object(glm.hosted,'ROOT',root):
                decision = glm.selection()
                self.assertEqual(decision['profile'],'direct32768')
                self.assertEqual([m['length_stops'] for m in decision['development']],[2,1])
                (root/'qualification.json').write_text(packed(decision))
                self.assertEqual(glm.selected(),'direct32768')
                log = second/'predictions.jsonl'
                records = list(glm.hosted.rows(log))
                records[0]['sent_body_sha256']='changed'
                log.write_text(''.join(packed(r)+'\n' for r in records))
                with self.assertRaisesRegex(ValueError,'payload'):
                    glm.selected()

    def test_small_checkpoint_rotations_and_large_roster(self):
        glm.check_plan()
        expected = {'stage20':180,'deadline':855,'expanded':9204,'length30':240,'length201':1368}
        ids = {lane:{c['request'] for _,batch in glm.batches(lane)[2] for c in batch} for lane in expected}
        self.assertEqual({lane:len(r) for lane,r in ids.items()},expected)
        self.assertFalse(ids['stage20'] & ids['deadline'])
        self.assertFalse(ids['length30'] & ids['length201'])
        self.assertNotIn('direct32768',glm.format_lane.OPTIONS)


if __name__ == '__main__':
    unittest.main()
