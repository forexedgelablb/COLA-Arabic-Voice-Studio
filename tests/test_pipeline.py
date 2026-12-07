import unittest, json
from pathlib import Path
import numpy as np
from pipeline import OFFICIAL_CHARACTERS, validate_episode, assemble_audio, format_srt

class PipelineTests(unittest.TestCase):
    def test_exact_official_cast(self):
        self.assertEqual(OFFICIAL_CHARACTERS, ("COLA", "BOU LE2CHE", "MR. FEHMEIN"))
    def test_accepts_cola(self):
        e={"lines":[{"character":"COLA","text":"مرحبا"}]}
        self.assertEqual(validate_episode(e)["lines"][0]["character"],"COLA")
    def test_rejects_unapproved_character(self):
        with self.assertRaisesRegex(ValueError,"Unknown character"):
            validate_episode({"lines":[{"character":"ABU FADI","text":"مرحبا"}]})
    def test_rejects_empty_lines(self):
        with self.assertRaisesRegex(ValueError,"at least one"):
            validate_episode({"lines":[]})
    def test_profiles_match_cast(self):
        p=json.loads(Path("voices/profiles.json").read_text(encoding="utf-8"))
        self.assertEqual(set(p),set(OFFICIAL_CHARACTERS))
    def test_pilot_uses_approved_cast(self):
        e=json.loads(Path("episodes/pilot.json").read_text(encoding="utf-8"))
        self.assertTrue(all(x["character"] in OFFICIAL_CHARACTERS for x in e["lines"]))
    def test_audio_order_and_pause(self):
        a=assemble_audio([np.array([.1,.2]),np.array([.3])],10,.2)
        np.testing.assert_allclose(a,np.array([.1,.2,0,0,.3],dtype=np.float32))
    def test_negative_pause_rejected(self):
        with self.assertRaisesRegex(ValueError,"pause_seconds"):
            assemble_audio([np.array([.1])],10,-.1)
    def test_srt_labels(self):
        s=format_srt([{"character":"COLA","text":"مرحبا","duration":1.0}])
        self.assertIn("COLA: مرحبا",s)

if __name__ == "__main__": unittest.main()
