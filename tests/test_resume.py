import unittest
from datetime import date

from scripts.render_resume import duration_label, employment_months, refresh_experience


class ResumeExperienceTests(unittest.TestCase):
    def test_closed_role_includes_end_month(self):
        role = {"company": "A", "start_date": "2020-05", "end_date": "2020-09"}
        self.assertEqual(len(employment_months(role, date(2026, 12, 3))), 5)

    def test_present_excludes_partial_current_month(self):
        role = {"company": "A", "start_date": "2020-09", "end_date": "present"}
        self.assertEqual(duration_label(len(employment_months(role, date(2026, 12, 3)))), "6 years 3 months")

    def test_overlaps_and_gaps_are_not_double_counted(self):
        document = {
            "cv": {"sections": {
                "Work Experience": [
                    {"company": "A", "position": "Back-End Engineer", "start_date": "2020-01", "end_date": "2020-06"},
                    {"company": "B", "position": "DevOps Engineer", "start_date": "2020-06", "end_date": "2020-08"},
                    {"company": "C", "position": "Site Reliability Engineer", "start_date": "2020-10", "end_date": "present"},
                ],
                "Summary": ["0+ years of professional engineering experience, including 0+ years in DevOps/SRE."],
            }}, "settings": {},
        }
        self.assertEqual(refresh_experience(document, date(2021, 1, 15)), (11, 6))

    def test_career_break_and_blogging_do_not_inflate_experience(self):
        document = {
            "cv": {"sections": {
                "Work Experience": [
                    {"company": "A", "position": "DevOps Engineer", "start_date": "2020-05", "end_date": "2020-09"},
                    {"company": "B", "position": "Site Reliability Engineer", "start_date": "2020-09", "end_date": "present"},
                ],
                "Career Break & Independent Work": [
                    {"name": "Career Break", "start_date": "2019-12", "end_date": "2020-05"},
                    {"name": "Technical Blogger", "date": "2017 – May 2020"},
                ],
                "Summary": ["0+ years of professional engineering experience, including 0+ years in DevOps/SRE."],
            }}, "settings": {},
        }
        self.assertEqual(refresh_experience(document, date(2021, 1, 15)), (8, 8))

    def test_current_month_and_invalid_dates(self):
        role = {"company": "A", "start_date": "2026-12", "end_date": "present"}
        self.assertEqual(duration_label(len(employment_months(role, date(2026, 12, 3)))), "Less than 1 month")
        role["start_date"] = "2027-01"
        with self.assertRaises(ValueError):
            employment_months(role, date(2026, 12, 3))
        role.update(start_date="2020-05", end_date="2020-04")
        with self.assertRaises(ValueError):
            employment_months(role, date(2026, 12, 3))


if __name__ == "__main__":
    unittest.main()
