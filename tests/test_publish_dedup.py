"""Verify duplicate prevention without calling the Instagram API."""
import unittest

from publish import publication_skip_reason


def job_manifest(prefix="new", date="2026-12-06"):
    return {
        "mode": "jobs",
        "date": date,
        "topic": f"India tech jobs {date}",
        "job_ids": [f"{prefix}-{i}" for i in range(9)],
    }


class PublicationDedupTests(unittest.TestCase):
    def test_different_jobs_can_publish_twice_same_day(self):
        manifest = job_manifest("second")
        history = [{
            "date": "2026-12-06",
            "topic": manifest["topic"],
            "mode": "jobs",
            "media_id": "123",
            "job_ids": job_manifest("first")["job_ids"],
        }]
        self.assertIsNone(publication_skip_reason(manifest, history))

    def test_repeated_job_id_skips_entire_carousel(self):
        history = [{
            "date": "2026-12-05",
            "topic": "India tech jobs 2026-12-05",
            "mode": "jobs",
            "job_ids": job_manifest("first")["job_ids"],
        }]
        manifest = job_manifest("second")
        manifest["job_ids"][4] = "first-0"
        self.assertIn("1 job ID", publication_skip_reason(manifest, history))

    def test_job_mode_rejects_missing_or_duplicate_ids(self):
        manifest = job_manifest()
        for bad in ([], ["one"], ["duplicate"] * 9, [""] + manifest["job_ids"][1:]):
            with self.subTest(ids=bad):
                with self.assertRaises(ValueError):
                    publication_skip_reason({**manifest, "job_ids": bad}, [])

    def test_concept_mode_keeps_once_per_day_protection(self):
        manifest = {"mode": "concepts", "date": "2026-12-06", "topic": "Fresh concept"}
        history = [{"mode": "concepts", "date": "2026-12-06",
                    "topic": "Earlier concept", "media_id": "987"}]
        self.assertIn("today", publication_skip_reason(manifest, history))

    def test_concept_mode_prevents_repeating_topic(self):
        manifest = {"mode": "concepts", "date": "2026-12-06", "topic": "Caching"}
        history = [{"mode": "concepts", "date": "2026-12-05", "topic": "Caching"}]
        self.assertIn("topic", publication_skip_reason(manifest, history))

    def test_concept_history_does_not_block_job_mode(self):
        history = [{"mode": "concepts", "date": "2026-12-06",
                    "topic": "India tech jobs 2026-12-06"}]
        self.assertIsNone(publication_skip_reason(job_manifest(), history))


if __name__ == "__main__":
    unittest.main()
