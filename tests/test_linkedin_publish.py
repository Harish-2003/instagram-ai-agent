import unittest
from linkedin_publish import select

def job(i, company):
    return dict(id=str(i), company=company, title="Engineer",
                location="India", experience="2 years", url=f"https://example.com/{i}")

class LinkedInSelectionTests(unittest.TestCase):
    def test_one_per_company(self):
        _, ids = select([job(1, "Acme"), job(2, " ACME "), job(3, "Other")], set(), lambda _: True)
        self.assertEqual(ids, ["1", "3"])

    def test_broken_link_allows_alternative(self):
        text, ids = select([job(1, "Acme"), job(2, "Acme")], set(), lambda url: url.endswith("/2"))
        self.assertEqual(ids, ["2"])
        self.assertNotIn("https://example.com/1", text)

    def test_seen_jobs(self):
        _, ids = select([job(1, "Acme"), job(2, "Acme")], {"1"}, lambda _: True)
        self.assertEqual(ids, ["2"])

    def test_maximum_nine(self):
        _, ids = select([job(i, f"Company {i}") for i in range(15)], set(), lambda _: True)
        self.assertEqual(len(ids), 9)
