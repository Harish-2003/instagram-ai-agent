import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from insta_agent.content import demo_post
from insta_agent.renderer import render_carousel


class TestRenderer(unittest.TestCase):
    def test_carousel_image_dimensions(self):
        from PIL import Image
        with TemporaryDirectory() as temp:
            files = render_carousel(demo_post(), Path(temp))
            self.assertEqual(len(files), 5)
            for file in files:
                with Image.open(file) as image:
                    self.assertEqual(image.size, (1080, 1350))
                    self.assertEqual(image.format, "JPEG")
