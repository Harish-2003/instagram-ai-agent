import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from insta_agent.job_posts import validate_feed, create_job_directory, render_job_carousel

def example_jobs():
    return [
        {"id": f"job{i}", "title": "Backend Engineer", "company": "DemoCompany",
         "location": "Hyderabad, India", "experience": "2-4 years (mentioned)",
         "url": f"https://example.org/job/{i}", "skills": ["Python","SQL"]}
        for i in range(9)
    ]

class JobFeedTests(unittest.TestCase):
    def test_valid_feed(self):
        feed = {"source": "AI-Job-Hunter", "generated_at": datetime.now(timezone.utc).isoformat(),
                "jobs": example_jobs()}
        self.assertEqual(len(validate_feed(feed)), 9)

    def test_eight_jobs_cannot_create_ten_slide_post(self):
        feed = {"source": "AI-Job-Hunter",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "jobs": example_jobs()[:8]}
        with self.assertRaisesRegex(RuntimeError, "Fewer than 9"):
            validate_feed(feed)

    def test_job_renderer_rejects_less_than_nine_jobs(self):
        with TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "Exactly 9"):
                render_job_carousel(example_jobs()[:8], Path(temp), datetime.now(timezone.utc))

    def test_stale_feed_is_rejected(self):
        feed = {"source": "AI-Job-Hunter",
                "generated_at": (datetime.now(timezone.utc)-timedelta(days=4)).isoformat(),
                "jobs": example_jobs()}
        with self.assertRaises(RuntimeError):
            validate_feed(feed)

    def test_bad_url_is_ignored(self):
        feed = {"source": "AI-Job-Hunter", "generated_at": datetime.now(timezone.utc).isoformat(),
                "jobs": [dict(example_jobs()[0],url="http://unsafe.invalid")]+example_jobs()[1:]}
        with self.assertRaises(RuntimeError):
            validate_feed(feed)

    def test_clickable_job_directory_escapes_html(self):
        with TemporaryDirectory() as temp:
            jobs = example_jobs()
            jobs[0]["title"] = "<script>alert(1)</script>"
            create_job_directory(Path(temp), jobs, datetime.now(timezone.utc))
            page = (Path(temp)/"index.html").read_text()
            self.assertIn("&lt;script&gt;", page)
            self.assertNotIn("<script>", page)

    def test_job_images_render(self):
        from PIL import Image
        with TemporaryDirectory() as temp:
            files = render_job_carousel(example_jobs(), Path(temp), datetime.now(timezone.utc))
            self.assertEqual(len(files), 10)
            for file in files:
                with Image.open(file) as img:
                    self.assertEqual(img.size, (1080,1350))

    def test_directory_accepts_small_feed_and_expires_old_jobs(self):
        now = datetime.now(timezone.utc)
        jobs = example_jobs()[:2]
        jobs[0]["first_seen"] = (now - timedelta(days=7)).isoformat()
        jobs[1]["first_seen"] = (now - timedelta(days=6)).isoformat()
        feed = {"source": "AI-Job-Hunter", "generated_at": now.isoformat(), "jobs": jobs}
        self.assertEqual([j["id"] for j in validate_feed(feed, now, require_carousel=False)], ["job1"])
