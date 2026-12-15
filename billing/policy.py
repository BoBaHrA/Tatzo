"""Preview-only jurisdiction policy. No network calls or fiscal submissions.

Only ordinary domestic French tattoo services are classified automatically.
All other scenarios fail closed for manual review. Legal review is required
before this policy is used for real documents or tax reporting.
"""
from dataclasses import dataclass
from datetime import date
from enum import Enum


class Route(str, Enum):
    DISABLED = "disabled"
    MANUAL_REVIEW = "manual_review"
    PREVIEW_B2B = "preview_b2b"
    PREVIEW_B2C = "preview_b2c"


@dataclass(frozen=True)
class FiscalContext:
    establishment_country: str
    customer_country: str
    customer_kind: str
    vat_regime: str
    business_size: str
    operation_date: date
    fiscal_enabled: bool = False
    domestic_standard_service_confirmed: bool = False


@dataclass(frozen=True)
class Decision:
    route: Route
    receive_required: bool = False
    emission_required: bool = False
    reason: str = ""
    policy_version: str = "FR-preview-2026-12-15"


def classify(context: FiscalContext) -> Decision:
    """Classify a preview; never authorize transmission or attest compliance."""
    if context.establishment_country != "FR":
        return Decision(Route.MANUAL_REVIEW, reason="Unsupported jurisdiction")
    if context.vat_regime not in {"franchise", "real"}:
        return Decision(Route.MANUAL_REVIEW, reason="Unconfirmed VAT scope")
    if context.business_size not in {"micro", "sme", "eti", "large"}:
        return Decision(Route.MANUAL_REVIEW, reason="Unconfirmed enterprise size")
    receiving = context.operation_date >= date(2026, 9, 1)
    deadline = date(2026 if context.business_size in {"eti", "large"} else 2027, 9, 1)
    emitting = context.operation_date >= deadline
    if not context.fiscal_enabled:
        return Decision(Route.DISABLED, receiving, emitting,
                        "Tatzo integration disabled; legal obligations remain")
    if (context.customer_country != "FR"
            or not context.domestic_standard_service_confirmed):
        return Decision(Route.MANUAL_REVIEW, receiving, emitting,
                        "Cross-border or non-standard transaction")
    if context.customer_kind == "taxable_business":
        return Decision(Route.PREVIEW_B2B, receiving, emitting)
    if context.customer_kind == "consumer":
        return Decision(Route.PREVIEW_B2C, receiving, emitting)
    return Decision(Route.MANUAL_REVIEW, receiving, emitting,
                    "Unconfirmed customer tax status")
