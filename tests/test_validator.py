import unittest

from agent.validator import verify_facts

SOURCE = """### Ping An Securities | Shenzhen
**Operations Manager** | 2020.08-2024.08
- Grew MAU from 100K to 280K (+180%)
- Contact: helen.he@example.com | +65 8372 4524
### XT.EXCHANGE | Singapore
"""

GENERATED_OK = """### Ping An Securities | Shenzhen
**Operations Manager** | 2020.08-2024.08
- Grew MAU from 100K to 280K (+180%)
- Contact: helen.he@example.com | +65 8372 4524
"""

GENERATED_FABRICATED = """### Ping An Securities | Shenzhen
**Operations Manager** | 2020.08-2024.08
- Grew MAU from 100K to 320K (+220%)
- Contact: helen.he@example.com | +65 8372 4524
### Faker Inc | New York
"""

JD = "We are Faker Inc, seeking a growth operator with 320K MAU experience."


class TestValidator(unittest.TestCase):
    def test_clean_resume_has_no_unverifiable_facts(self):
        report = verify_facts(SOURCE, GENERATED_OK)
        self.assertEqual(len(report.unverifiable), 0)

    def test_fabricated_number_and_company_are_flagged(self):
        report = verify_facts(SOURCE, GENERATED_FABRICATED)
        flagged = {f.fact for f in report.unverifiable}
        self.assertIn("320K", flagged)
        self.assertIn("220%", flagged)
        self.assertIn("Faker Inc", flagged)

    def test_number_from_jd_is_marked_but_company_stays_flagged(self):
        report = verify_facts(SOURCE, GENERATED_FABRICATED, JD)
        flagged = {f.fact for f in report.unverifiable}
        # A number that appears in the JD is marked "from_jd", not a fabrication
        self.assertNotIn("320K", flagged)
        # ...but a company mentioned in the JD is NOT evidence of employment
        self.assertIn("Faker Inc", flagged)

    def test_verified_count_is_positive(self):
        report = verify_facts(SOURCE, GENERATED_OK)
        self.assertGreater(report.verified, 0)


if __name__ == "__main__":
    unittest.main()
