import unittest
from dataclasses import replace
from datetime import date

from billing.policy import FiscalContext, Route, classify


class FiscalPolicyTests(unittest.TestCase):
    def setUp(self):
        self.context = FiscalContext(
            establishment_country="FR", customer_country="FR",
            customer_kind="consumer", vat_regime="franchise",
            business_size="micro", operation_date=date(2027, 9, 1),
            fiscal_enabled=True, domestic_standard_service_confirmed=True,
        )

    def test_micro_b2c(self):
        decision = classify(self.context)
        self.assertEqual(decision.route, Route.PREVIEW_B2C)
        self.assertTrue(decision.emission_required)

    def test_domestic_b2b(self):
        self.assertEqual(classify(replace(self.context,
            customer_kind="taxable_business")).route, Route.PREVIEW_B2B)

    def test_receiving_before_emission(self):
        decision = classify(replace(self.context, operation_date=date(2026, 9, 1)))
        self.assertTrue(decision.receive_required)
        self.assertFalse(decision.emission_required)

    def test_large_company(self):
        decision = classify(replace(self.context, business_size="large",
            operation_date=date(2026, 9, 1)))
        self.assertTrue(decision.emission_required)

    def test_disabled_does_not_remove_obligation(self):
        decision = classify(replace(self.context, fiscal_enabled=False))
        self.assertEqual(decision.route, Route.DISABLED)
        self.assertTrue(decision.emission_required)

    def test_unimplemented_jurisdiction(self):
        self.assertEqual(classify(replace(self.context,
            establishment_country="BE")).route, Route.MANUAL_REVIEW)

    def test_cross_border_and_unknown_scope(self):
        for context in (
            replace(self.context, customer_country="BE"),
            replace(self.context, vat_regime="unknown"),
            replace(self.context, customer_kind="unknown"),
            replace(self.context, domestic_standard_service_confirmed=False),
        ):
            with self.subTest(context=context):
                self.assertEqual(classify(context).route, Route.MANUAL_REVIEW)


if __name__ == "__main__":
    unittest.main()
