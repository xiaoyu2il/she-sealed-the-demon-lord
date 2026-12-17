"""story_engine 的单元测试：剧本完整性、数值与结局、导出格式。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from story_engine import CHARACTERS, EPISODES, Choice, GameState, export_episode


class TestScriptIntegrity(unittest.TestCase):
    def test_two_episodes_six_scenes_each(self):
        self.assertEqual(len(EPISODES), 2)
        for ep in EPISODES:
            self.assertEqual(len(ep.scenes), 6)
            self.assertEqual(ep.runtime_seconds, 60)

    def test_every_scene_has_narration_and_camera(self):
        for ep in EPISODES:
            for scene in ep.scenes:
                self.assertTrue(scene.narration)
                self.assertTrue(scene.camera)

    def test_characters_complete(self):
        self.assertEqual(set(CHARACTERS), {"沈清瑶", "顾长渊", "玄衡长老"})
        for info in CHARACTERS.values():
            self.assertIn("秘密", info)


class TestGameState(unittest.TestCase):
    def test_apply_clamps_to_range(self):
        state = GameState(trust=95, demonic=5)
        state.apply(Choice("x", trust_delta=50, demonic_delta=-50))
        self.assertEqual(state.trust, 100)
        self.assertEqual(state.demonic, 0)

    def test_good_ending(self):
        title, _ = GameState(trust=90, demonic=20).ending()
        self.assertIn("带他回家", title)

    def test_bad_ending(self):
        title, _ = GameState(trust=90, demonic=95).ending()
        self.assertIn("魔渊同坠", title)

    def test_neutral_ending(self):
        title, _ = GameState(trust=50, demonic=60).ending()
        self.assertIn("再次封印", title)


class TestExport(unittest.TestCase):
    def test_export_contains_title_and_scenes(self):
        text = export_episode(EPISODES[0])
        self.assertIn("她亲手封印的魔尊", text)
        self.assertIn("第6场", text)
        self.assertIn("未完待续", EPISODES[0].scenes[-1].camera)


if __name__ == "__main__":
    unittest.main()
