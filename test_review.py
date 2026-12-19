import unittest
from datetime import date
from review import review

TODAY = date(2026, 6, 30)
BASE = dict(account="staff", kind="human", privileged="no",
            owner="team", last_used="2026-04-02")


class ReviewTests(unittest.TestCase):
    def test_89_days(self):
        self.assertEqual(review([BASE], TODAY), [])

    def test_exactly_90_days(self):
        result = review([dict(BASE, last_used="2026-04-01")], TODAY)
        self.assertEqual(result[0]["reasons"], ["stale_activity"])

    def test_unknown_is_not_stale(self):
        row = dict(BASE, kind="service", last_used="", owner="", privileged="yes")
        self.assertEqual(review([row], TODAY)[0]["reasons"],
                         ["privileged_review", "missing_owner", "unknown_activity"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            review([BASE, BASE], TODAY)

    def test_invalid_records(self):
        for change in (dict(last_used="2027-01-01"), dict(last_used="bad"),
                       dict(privileged="maybe"), dict(account=""), dict(extra="x")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                review([dict(BASE, **change)], TODAY)

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            review([BASE], TODAY, 0)
