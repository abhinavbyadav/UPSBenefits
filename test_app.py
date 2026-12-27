import unittest

from benefits import calculate_benefits
from report import create_benefits_pdf


class CalculateBenefitsTests(unittest.TestCase):
    def test_full_payout_at_25_years(self):
        result = calculate_benefits(80_000, 127_500, 25, 0, 0, 0)

        self.assertEqual(result.monthly_assured_payout, 40_000)
        self.assertEqual(result.monthly_family_payout, 24_000)
        self.assertEqual(result.lump_sum_payment, 637_500)
        self.assertAlmostEqual(result.gratuity_payment, 1_838_942.3076923077)

    def test_proportionate_payout_and_minimum_at_10_years(self):
        result = calculate_benefits(40_000, 75_000, 10, 0, 0, 0)

        self.assertEqual(result.payout_factor, 0.4)
        self.assertEqual(result.monthly_assured_payout, 10_000)

    def test_no_assured_payout_below_10_years(self):
        result = calculate_benefits(80_000, 127_500, 9, 11, 0, 0)

        self.assertFalse(result.eligible)
        self.assertEqual(result.monthly_assured_payout, 0)

    def test_service_above_25_years_is_capped_for_assured_payout(self):
        result = calculate_benefits(80_000, 127_500, 30, 0, 0, 0)

        self.assertEqual(result.payout_factor, 1)
        self.assertEqual(result.monthly_assured_payout, 40_000)
        self.assertEqual(result.completed_six_month_periods, 60)

    def test_lump_sum_counts_only_completed_six_month_periods(self):
        result = calculate_benefits(80_000, 90_000, 10, 5, 0, 0)

        self.assertEqual(result.completed_six_month_periods, 20)
        self.assertEqual(result.lump_sum_payment, 180_000)

    def test_corpus_withdrawal_reduces_pension_proportionately(self):
        result = calculate_benefits(
            80_000,
            127_500,
            25,
            0,
            0,
            0,
            corpus_amount=10_000_000,
            corpus_withdrawal_percent=60,
        )

        self.assertEqual(result.corpus_withdrawal_amount, 6_000_000)
        self.assertEqual(result.monthly_payout_reduction, 24_000)
        self.assertEqual(result.monthly_payout_after_withdrawal, 16_000)
        self.assertEqual(result.annual_payout_after_withdrawal, 192_000)
        self.assertEqual(result.monthly_family_payout, 9_600)
        self.assertEqual(result.total_one_time_payments, 8_476_442.307692308)

    def test_leave_encashment_uses_lap_first_and_caps_combined_days(self):
        result = calculate_benefits(80_000, 120_000, 25, 0, 250, 100)

        self.assertEqual(result.lap_days_encashed, 250)
        self.assertEqual(result.lhap_days_encashed, 50)
        self.assertEqual(result.excluded_leave_days, 50)
        self.assertEqual(result.lap_encashment, 1_000_000)
        self.assertEqual(result.lhap_encashment, 100_000)
        self.assertEqual(result.total_leave_encashment, 1_100_000)

    def test_gratuity_respects_service_and_amount_caps(self):
        below_minimum = calculate_benefits(80_000, 200_000, 4, 11, 0, 0)
        service_capped = calculate_benefits(80_000, 100_000, 35, 0, 0, 0)
        amount_capped = calculate_benefits(80_000, 200_000, 35, 0, 0, 0)

        self.assertEqual(below_minimum.gratuity_payment, 0)
        self.assertEqual(service_capped.gratuity_payment, 1_650_000)
        self.assertEqual(amount_capped.gratuity_payment, 2_500_000)

    def test_rejects_negative_pay(self):
        with self.assertRaises(ValueError):
            calculate_benefits(-1, 75_000, 25, 0, 0, 0)

    def test_rejects_invalid_additional_months(self):
        with self.assertRaises(ValueError):
            calculate_benefits(40_000, 75_000, 25, 12, 0, 0)

    def test_rejects_negative_leave_balance(self):
        with self.assertRaises(ValueError):
            calculate_benefits(40_000, 75_000, 25, 0, -1, 0)

    def test_rejects_withdrawal_above_sixty_percent(self):
        with self.assertRaises(ValueError):
            calculate_benefits(
                40_000,
                75_000,
                25,
                0,
                0,
                0,
                corpus_withdrawal_percent=61,
            )

    def test_pdf_report_includes_optional_name_and_is_a_pdf(self):
        benefits = calculate_benefits(80_000, 127_500, 25, 0, 0, 0)

        report = create_benefits_pdf(
            name="Asha & Co",
            benefits=benefits,
            average_basic_pay=80_000,
            last_drawn_emoluments=127_500,
            corpus_amount=1_000_000,
            lap_balance_days=30,
            lhap_balance_days=20,
        )

        self.assertTrue(report.startswith(b"%PDF-"))
        self.assertIn(b"Asha & Co", report)
        self.assertIn(b"TOTAL ESTIMATED ONE-TIME PAYMENTS", report)
        self.assertIn(b"Formula and calculation audit", report)
        self.assertIn(b"Formula: last-drawn monthly emoluments", report)

    def test_pdf_report_allows_blank_optional_name(self):
        benefits = calculate_benefits(80_000, 127_500, 25, 0, 0, 0)

        report = create_benefits_pdf(
            name="",
            benefits=benefits,
            average_basic_pay=80_000,
            last_drawn_emoluments=127_500,
            corpus_amount=0,
            lap_balance_days=0,
            lhap_balance_days=0,
        )

        self.assertTrue(report.startswith(b"%PDF-"))

    def test_pdf_report_rejects_name_outside_supported_character_set(self):
        benefits = calculate_benefits(80_000, 127_500, 25, 0, 0, 0)

        with self.assertRaisesRegex(ValueError, "Latin-character name"):
            create_benefits_pdf(
                name="नमस्ते",
                benefits=benefits,
                average_basic_pay=80_000,
                last_drawn_emoluments=127_500,
                corpus_amount=0,
                lap_balance_days=0,
                lhap_balance_days=0,
            )


if __name__ == "__main__":
    unittest.main()
