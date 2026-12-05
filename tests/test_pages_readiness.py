import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock
from publish import wait_for_images


class PagesReadinessTests(unittest.TestCase):
    def test_wait_requires_matching_bytes(self):
        with TemporaryDirectory() as temp:
            file = Path(temp) / "slide_01.jpg"
            file.write_bytes(b"correct-image")
            response = Mock(status_code=200, content=b"correct-image",
                            headers={"Content-Type": "image/jpeg"})
            with patch("publish.requests.Session") as factory:
                factory.return_value.__enter__.return_value.get.return_value = response
                wait_for_images(["https://example.com/posts/slide_01.jpg"], [file], timeout=1)
                url = factory.return_value.__enter__.return_value.get.call_args.args[0]
                self.assertIn("readiness_check=", url)

    def test_http_404_is_explained(self):
        with TemporaryDirectory() as temp:
            file = Path(temp) / "slide.jpg"
            file.write_bytes(b"test")
            response = Mock(status_code=404, content=b"missing",
                            headers={"Content-Type": "text/html"})
            with patch("publish.requests.Session") as factory, patch("publish.time.sleep"):
                factory.return_value.__enter__.return_value.get.return_value = response
                with patch("publish.time.monotonic", side_effect=[0, 2]):
                    with self.assertRaisesRegex(TimeoutError, "HTTP 404"):
                        wait_for_images(["https://example.com/a.jpg"], [file], timeout=1)

    def test_count_mismatch_fails_before_requests(self):
        with self.assertRaises(ValueError):
            wait_for_images(["https://example.com/a.jpg"], [], timeout=1)
