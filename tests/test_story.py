import json
import unittest

from roblox_story_factory.story import validate_story


class ValidateStoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = {
            "title": "The Hidden Obby",
            "description": "A player discovers a secret route.",
            "narration": "Mika found a hidden route in the obstacle course.",
            "scenes": [
                {"heading": "A strange checkpoint", "caption": "Mika spots a glowing block."},
                {"heading": "The shortcut", "caption": "A secret route appears."},
                {"heading": "A close finish", "caption": "Mika reaches the final platform."},
            ],
        }

    def test_valid_story_is_returned(self) -> None:
        story = validate_story(json.dumps(self.payload))
        self.assertEqual(story["title"], "The Hidden Obby")
        self.assertEqual(len(story["scenes"]), 3)

    def test_missing_required_text_is_rejected(self) -> None:
        self.payload["title"] = " "
        with self.assertRaisesRegex(ValueError, "title"):
            validate_story(json.dumps(self.payload))

    def test_scene_count_outside_range_is_rejected(self) -> None:
        self.payload["scenes"] = self.payload["scenes"][:2]
        with self.assertRaisesRegex(ValueError, "between 3 and 8"):
            validate_story(json.dumps(self.payload))

    def test_incomplete_scene_is_rejected(self) -> None:
        self.payload["scenes"][1]["caption"] = ""
        with self.assertRaisesRegex(ValueError, "Scene 2"):
            validate_story(json.dumps(self.payload))

    def test_invalid_json_is_reported(self) -> None:
        with self.assertRaisesRegex(ValueError, "invalid JSON"):
            validate_story("{")


if __name__ == "__main__":
    unittest.main()
