import unittest
from unittest.mock import patch
from insta_agent.instagram import InstagramPublisher


class TestPublisher(unittest.TestCase):
    def test_credentials(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(RuntimeError):
                InstagramPublisher()

    def test_secure_images(self):
        publisher = InstagramPublisher(token="test", user_id="123")
        with self.assertRaises(ValueError):
            publisher.publish_carousel(["http://example.com/a.jpg", "https://example.com/b.jpg"], "caption")

    def test_publish_sequence(self):
        publisher = InstagramPublisher(token="test", user_id="123")
        with patch.object(publisher, "_post", side_effect=[{"id":"c1"},{"id":"c2"},{"id":"p"},{"id":"done"}]) as post, patch.object(publisher, "_wait") as wait:
            self.assertEqual(publisher.publish_carousel(["https://example.com/a.jpg","https://example.com/b.jpg"], "caption"), "done")
            self.assertEqual(post.call_count, 4)
            self.assertEqual(wait.call_count, 3)
