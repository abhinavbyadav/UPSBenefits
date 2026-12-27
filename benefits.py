from dataclasses import dataclass


MINIMUM_QUALIFYING_MONTHS = 120
FULL_PAYOUT_MONTHS = 300
MINIMUM_MONTHLY_PAYOUT = 10_000
FAMILY_PAYOUT_RATE = 0.60
LUMP_SUM_PER_SIX_MONTHS = 0.10
MINIMUM_GRATUITY_SERVICE_MONTHS = 60
GRATUITY_MONTHS_FACTOR = 15 / 26
MAX_GRATUITY_EMOLUMENT_MULTIPLE = 16.5
MAX_GRATUITY_AMOUNT = 2_500_000
MAX_LEAVE_ENCASHMENT_DAYS = 300


@dataclass(frozen=True)
class RetirementBenefits:
    qualifying_months: int
    eligible: bool
    payout_factor: float
    monthly_assured_payout: float
    annual_assured_payout: float
    monthly_payout_reduction: float
    monthly_payout_after_withdrawal: float
    annual_payout_after_withdrawal: float
    monthly_family_payout: float
    corpus_withdrawal_percent: int
    corpus_withdrawal_amount: float
    completed_six_month_periods: int
    lump_sum_payment: float
    gratuity_payment: float
    lap_days_encashed: int
    lhap_days_encashed: int
    excluded_leave_days: int
    lap_encashment: float
    lhap_encashment: float
    total_leave_encashment: float
    total_one_time_payments: float


def calculate_benefits(
    average_basic_pay: float,
    last_drawn_emoluments: float,
    service_years: int,
    service_months: int,
    lap_balance_days: int,
    lhap_balance_days: int,
    corpus_amount: float = 0,
    corpus_withdrawal_percent: int = 0,
) -> RetirementBenefits:
    """Estimate UPS benefits for superannuation using the entered pay and service."""
    if average_basic_pay < 0 or last_drawn_emoluments < 0 or corpus_amount < 0:
        raise ValueError("Pay and emolument amounts cannot be negative.")
    if service_years < 0 or not 0 <= service_months <= 11:
        raise ValueError("Enter non-negative service years and 0 to 11 extra months.")
    if lap_balance_days < 0 or lhap_balance_days < 0:
        raise ValueError("Leave balances cannot be negative.")
    if not 0 <= corpus_withdrawal_percent <= 60:
        raise ValueError("Corpus withdrawal percentage must be between 0 and 60.")

    qualifying_months = service_years * 12 + service_months
    eligible = qualifying_months >= MINIMUM_QUALIFYING_MONTHS
    payout_factor = min(qualifying_months / FULL_PAYOUT_MONTHS, 1.0) if eligible else 0.0
    monthly_assured_payout = (
        max(average_basic_pay * 0.50 * payout_factor, MINIMUM_MONTHLY_PAYOUT)
        if eligible
        else 0.0
    )
    monthly_payout_reduction = (
        monthly_assured_payout * corpus_withdrawal_percent / 100
    )
    monthly_payout_after_withdrawal = (
        monthly_assured_payout - monthly_payout_reduction
    )
    corpus_withdrawal_amount = corpus_amount * corpus_withdrawal_percent / 100
    completed_six_month_periods = qualifying_months // 6
    lump_sum_payment = (
        last_drawn_emoluments
        * LUMP_SUM_PER_SIX_MONTHS
        * completed_six_month_periods
    )
    gratuity_payment = 0.0
    if qualifying_months >= MINIMUM_GRATUITY_SERVICE_MONTHS:
        completed_gratuity_years = qualifying_months // 12
        gratuity_payment = min(
            last_drawn_emoluments * GRATUITY_MONTHS_FACTOR * completed_gratuity_years,
            last_drawn_emoluments * MAX_GRATUITY_EMOLUMENT_MULTIPLE,
            MAX_GRATUITY_AMOUNT,
        )

    lap_days_encashed = min(lap_balance_days, MAX_LEAVE_ENCASHMENT_DAYS)
    lhap_days_encashed = min(
        lhap_balance_days,
        MAX_LEAVE_ENCASHMENT_DAYS - lap_days_encashed,
    )
    excluded_leave_days = (
        lap_balance_days + lhap_balance_days - lap_days_encashed - lhap_days_encashed
    )
    lap_encashment = last_drawn_emoluments * lap_days_encashed / 30
    lhap_monthly_emoluments = last_drawn_emoluments * 0.5
    lhap_encashment = lhap_monthly_emoluments * lhap_days_encashed / 30

    return RetirementBenefits(
        qualifying_months=qualifying_months,
        eligible=eligible,
        payout_factor=payout_factor,
        monthly_assured_payout=monthly_assured_payout,
        annual_assured_payout=monthly_assured_payout * 12,
        monthly_payout_reduction=monthly_payout_reduction,
        monthly_payout_after_withdrawal=monthly_payout_after_withdrawal,
        annual_payout_after_withdrawal=monthly_payout_after_withdrawal * 12,
        monthly_family_payout=(
            monthly_payout_after_withdrawal * FAMILY_PAYOUT_RATE
        ),
        corpus_withdrawal_percent=corpus_withdrawal_percent,
        corpus_withdrawal_amount=corpus_withdrawal_amount,
        completed_six_month_periods=completed_six_month_periods,
        lump_sum_payment=lump_sum_payment,
        gratuity_payment=gratuity_payment,
        lap_days_encashed=lap_days_encashed,
        lhap_days_encashed=lhap_days_encashed,
        excluded_leave_days=excluded_leave_days,
        lap_encashment=lap_encashment,
        lhap_encashment=lhap_encashment,
        total_leave_encashment=lap_encashment + lhap_encashment,
        total_one_time_payments=(
            corpus_withdrawal_amount
            + lump_sum_payment
            + gratuity_payment
            + lap_encashment
            + lhap_encashment
        ),
    )
