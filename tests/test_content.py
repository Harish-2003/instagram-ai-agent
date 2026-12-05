import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from insta_agent.content import demo_post, normalize_post
from insta_agent.history import load_history, pick_topic, save_history
from insta_agent.hosting import make_pages_bundle


class TestContent(unittest.TestCase):
    def test_demo(self):
        self.assertEqual(len(demo_post().slides), 5)

    def test_slide_count(self):
        with self.assertRaises(ValueError):
            normalize_post({"topic": "Long topic", "caption": "Long enough caption", "slides": []})

    def test_topic_rotation(self):
        first = pick_topic([])
        self.assertNotEqual(first, pick_topic([{"topic": first}]))

    def test_persistent_history(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "history.json"
            save_history(path, [], "Redis", "123")
            self.assertEqual(load_history(path)[0]["media_id"], "123")

    def test_pages_bundle(self):
        with TemporaryDirectory() as temp, patch.dict("os.environ", {"GITHUB_PAGES_BASE_URL": "https://example.com/site"}):
            file = Path(temp) / "slide.jpg"
            file.write_bytes(b"jpeg")
            urls = make_pages_bundle([file], Path(temp) / "site", "post-123")
            self.assertEqual(urls[0], "https://example.com/site/posts/post-123/slide.jpg")
            self.assertIn("slide.jpg", (Path(temp) / "site" / "index.html").read_text(encoding="utf-8"))

    def test_visual_labels(self):
        post = demo_post()
        self.assertEqual(post.slides[1].visual, ("IN MEMORY", "FAST READS"))
        self.assertEqual(len(post.slides[2].visual), 3)
