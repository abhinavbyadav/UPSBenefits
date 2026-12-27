from datetime import date
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from benefits import RetirementBenefits


NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#2F6B9A")
TEAL = colors.HexColor("#2D8A82")
LIGHT_BLUE = colors.HexColor("#EAF1F6")
LIGHT_GRAY = colors.HexColor("#F3F5F7")
MID_GRAY = colors.HexColor("#65717C")
DARK_GRAY = colors.HexColor("#26323C")


def _money(amount: float) -> str:
    return f"INR {amount:,.0f}"


def _pdf_safe_text(text: str) -> str:
    try:
        text.encode("cp1252")
    except UnicodeEncodeError as error:
        raise ValueError(
            "Use a Latin-character name for this PDF report, or leave the name blank."
        ) from error
    return text


def _draw_formula_row(
    page: canvas.Canvas,
    x: float,
    y: float,
    width: float,
    title: str,
    formula: str,
    calculation: str,
    result: str,
) -> float:
    page.setFillColor(DARK_GRAY)
    page.setFont("Helvetica-Bold", 8)
    page.drawString(x, y, title)
    page.drawRightString(x + width, y, result)
    y -= 10

    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 7.5)
    for prefix, text in (("Formula: ", formula), ("Using your inputs: ", calculation)):
        for line in simpleSplit(prefix + text, "Helvetica", 7.5, width):
            page.drawString(x, y, line)
            y -= 9
    return y - 4


def create_benefits_pdf(
    name: str,
    benefits: RetirementBenefits,
    average_basic_pay: float,
    last_drawn_emoluments: float,
    corpus_amount: float,
    lap_balance_days: int,
    lhap_balance_days: int,
) -> bytes:
    """Create a visual summary and a formula-by-formula calculation audit."""
    output = BytesIO()
    page = canvas.Canvas(output, pagesize=A4, pageCompression=0)
    width, height = A4
    margin = 38
    content_width = width - margin * 2

    page.setFillColor(NAVY)
    page.roundRect(margin, height - 102, content_width, 64, 10, fill=1, stroke=0)
    page.setFillColor(colors.white)
    page.setFont("Helvetica-Bold", 17)
    page.drawString(margin + 16, height - 63, "UPS Retirement Benefits")
    page.setFont("Helvetica", 9)
    page.drawString(
        margin + 16,
        height - 83,
        f"Estimate prepared {date.today().strftime('%d %b %Y')}",
    )
    safe_name = _pdf_safe_text(name.strip())
    if safe_name:
        page.setFont("Helvetica-Bold", 10)
        page.drawRightString(width - margin - 16, height - 77, safe_name)

    page.setFillColor(DARK_GRAY)
    page.setFont("Helvetica-Bold", 12)
    page.drawString(margin, height - 128, "Monthly pension from retirement onwards")

    card_y = height - 226
    page.setFillColor(LIGHT_BLUE)
    page.roundRect(margin, card_y, content_width, 78, 8, fill=1, stroke=0)
    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 9)
    page.drawString(margin + 14, card_y + 57, "ESTIMATED MONTHLY PENSION")
    page.setFillColor(NAVY)
    page.setFont("Helvetica-Bold", 22)
    page.drawString(
        margin + 14,
        card_y + 29,
        _money(benefits.monthly_payout_after_withdrawal),
    )
    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 8)
    page.drawString(
        margin + 14,
        card_y + 13,
        f"Corpus withdrawal {benefits.corpus_withdrawal_percent}% "
        f"(reduction {_money(benefits.monthly_payout_reduction)}/month)",
    )
    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 9)
    page.drawRightString(
        width - margin - 14,
        card_y + 57,
        "Indicative family payout",
    )
    page.setFillColor(TEAL)
    page.setFont("Helvetica-Bold", 14)
    page.drawRightString(
        width - margin - 14,
        card_y + 34,
        _money(benefits.monthly_family_payout),
    )

    page.setFillColor(DARK_GRAY)
    page.setFont("Helvetica-Bold", 9)
    page.drawString(margin, card_y - 18, "PENSION BEFORE AND AFTER CORPUS WITHDRAWAL")
    bar_x = margin + 172
    bar_width = content_width - 270
    monthly_max = max(benefits.monthly_assured_payout, 1)
    for index, (label, amount, color) in enumerate(
        (
            ("Before withdrawal", benefits.monthly_assured_payout, BLUE),
            ("After withdrawal", benefits.monthly_payout_after_withdrawal, TEAL),
        )
    ):
        y = card_y - 39 - index * 19
        page.setFillColor(MID_GRAY)
        page.setFont("Helvetica", 8)
        page.drawString(margin, y + 2, label)
        page.setFillColor(LIGHT_GRAY)
        page.roundRect(bar_x, y, bar_width, 9, 4, fill=1, stroke=0)
        page.setFillColor(color)
        page.roundRect(
            bar_x,
            y,
            bar_width * amount / monthly_max,
            9,
            4,
            fill=1,
            stroke=0,
        )
        page.setFillColor(DARK_GRAY)
        page.drawRightString(
            width - margin,
            y + 1,
            _money(amount),
        )

    section_y = card_y - 95
    page.setFillColor(DARK_GRAY)
    page.setFont("Helvetica-Bold", 12)
    page.drawString(margin, section_y, "One-time payments on the retirement date")
    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 8)
    page.drawString(margin, section_y - 15, "PAYMENT BREAKDOWN")

    one_time_items = (
        ("Corpus withdrawal", benefits.corpus_withdrawal_amount),
        ("UPS service-based lump sum", benefits.lump_sum_payment),
        ("Estimated gratuity", benefits.gratuity_payment),
        (f"LAP leave encashment ({benefits.lap_days_encashed} days)", benefits.lap_encashment),
        (f"LHAP leave encashment ({benefits.lhap_days_encashed} days)", benefits.lhap_encashment),
    )
    one_time_max = max((amount for _, amount in one_time_items), default=0) or 1
    one_time_bar_x = margin + 205
    one_time_bar_width = 180
    for index, (label, amount) in enumerate(one_time_items):
        y = section_y - 37 - index * 22
        page.setFillColor(DARK_GRAY)
        page.setFont("Helvetica", 8)
        page.drawString(margin, y + 2, _pdf_safe_text(label))
        page.setFillColor(LIGHT_GRAY)
        page.roundRect(one_time_bar_x, y, one_time_bar_width, 8, 4, fill=1, stroke=0)
        if amount > 0:
            page.setFillColor(BLUE if index < 3 else TEAL)
            page.roundRect(
                one_time_bar_x,
                y,
                one_time_bar_width * amount / one_time_max,
                8,
                4,
                fill=1,
                stroke=0,
            )
        page.setFillColor(DARK_GRAY)
        page.setFont("Helvetica-Bold", 8)
        page.drawRightString(width - margin, y + 1, _money(amount))

    total_y = section_y - 157
    page.setFillColor(NAVY)
    page.roundRect(margin, total_y - 22, content_width, 38, 7, fill=1, stroke=0)
    page.setFillColor(colors.white)
    page.setFont("Helvetica-Bold", 10)
    page.drawString(margin + 12, total_y - 1, "TOTAL ESTIMATED ONE-TIME PAYMENTS")
    page.drawRightString(
        width - margin - 12,
        total_y - 1,
        _money(benefits.total_one_time_payments),
    )

    details_y = total_y - 43
    page.setFillColor(LIGHT_GRAY)
    page.roundRect(margin, details_y - 51, content_width, 42, 6, fill=1, stroke=0)
    page.setFillColor(DARK_GRAY)
    page.setFont("Helvetica-Bold", 8)
    page.drawString(margin + 10, details_y - 25, "Calculation inputs")
    page.setFont("Helvetica", 8)
    page.drawString(
        margin + 10,
        details_y - 40,
        f"Service: {benefits.qualifying_months} months  |  "
        f"Average basic pay: {_money(average_basic_pay)}  |  "
        f"Last drawn (Basic Pay + DA): {_money(last_drawn_emoluments)}",
    )
    page.drawString(
        margin + 10,
        details_y - 52,
        f"Corpus withdrawal: {benefits.corpus_withdrawal_percent}% of "
        f"{_money(corpus_amount)}  |  Leave days excluded by 300-day cap: "
        f"{benefits.excluded_leave_days}",
    )

    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 7)
    page.drawString(
        margin,
        31,
        "Indicative estimate only; subject to applicable UPS rules and service records. "
        "Dearness relief and taxes are excluded.  Page 1 of 2.",
    )

    page.showPage()
    page.setFillColor(NAVY)
    page.roundRect(margin, height - 90, content_width, 52, 10, fill=1, stroke=0)
    page.setFillColor(colors.white)
    page.setFont("Helvetica-Bold", 15)
    page.drawString(margin + 16, height - 61, "Formula and calculation audit")
    if safe_name:
        page.setFont("Helvetica", 9)
        page.drawRightString(width - margin - 16, height - 77, safe_name)

    y = height - 112
    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 8)
    page.drawString(
        margin,
        y,
        "Amounts below use the entered values. INR amounts are rounded to whole rupees for display.",
    )
    y -= 24

    def section(title: str) -> None:
        nonlocal y
        page.setFillColor(LIGHT_BLUE)
        page.roundRect(margin, y - 5, content_width, 17, 4, fill=1, stroke=0)
        page.setFillColor(NAVY)
        page.setFont("Helvetica-Bold", 9)
        page.drawString(margin + 7, y, title)
        y -= 23

    def formula_row(
        title: str,
        formula: str,
        calculation: str,
        result: str,
    ) -> None:
        nonlocal y
        y = _draw_formula_row(
            page,
            margin + 7,
            y,
            content_width - 14,
            title,
            formula,
            calculation,
            result,
        )

    qualifying_months = benefits.qualifying_months
    completed_periods = benefits.completed_six_month_periods
    selected_percent = benefits.corpus_withdrawal_percent

    section("Service and recurring monthly pension")
    formula_row(
        "Qualifying service",
        "service years * 12 + additional service months",
        f"{qualifying_months // 12} * 12 + {qualifying_months % 12} = {qualifying_months} months",
        f"{qualifying_months} months",
    )
    formula_row(
        "Completed six-month periods",
        "floor(qualifying service months / 6)",
        f"floor({qualifying_months} / 6) = {completed_periods}",
        str(completed_periods),
    )
    formula_row(
        "UPS payout factor",
        "0 below 120 qualifying months; otherwise min(months / 300, 1)",
        (
            f"0 because {qualifying_months} < 120"
            if not benefits.eligible
            else f"min({qualifying_months} / 300, 1) = {benefits.payout_factor:.1%}"
        ),
        f"{benefits.payout_factor:.1%}",
    )
    formula_row(
        "Monthly assured payout before withdrawal",
        "0 if not eligible; otherwise max(average basic pay * 50% * payout factor, INR 10,000)",
        (
            "not eligible for the estimated assured payout"
            if not benefits.eligible
            else (
                f"max({_money(average_basic_pay)} * 50% * "
                f"{benefits.payout_factor:.1%}, INR 10,000) = "
                f"{_money(benefits.monthly_assured_payout)}"
            )
        ),
        _money(benefits.monthly_assured_payout),
    )
    formula_row(
        "Corpus withdrawal",
        "individual corpus * selected withdrawal percentage",
        f"{_money(corpus_amount)} * {selected_percent}% = "
        f"{_money(benefits.corpus_withdrawal_amount)}",
        _money(benefits.corpus_withdrawal_amount),
    )
    formula_row(
        "Monthly pension reduction",
        "monthly assured payout * selected withdrawal percentage",
        f"{_money(benefits.monthly_assured_payout)} * {selected_percent}% = "
        f"{_money(benefits.monthly_payout_reduction)}",
        _money(benefits.monthly_payout_reduction),
    )
    formula_row(
        "Monthly pension after withdrawal",
        "monthly assured payout - monthly pension reduction",
        f"{_money(benefits.monthly_assured_payout)} - "
        f"{_money(benefits.monthly_payout_reduction)} = "
        f"{_money(benefits.monthly_payout_after_withdrawal)}",
        _money(benefits.monthly_payout_after_withdrawal),
    )
    formula_row(
        "Indicative monthly family payout",
        "monthly pension after withdrawal * 60%",
        f"{_money(benefits.monthly_payout_after_withdrawal)} * 60% = "
        f"{_money(benefits.monthly_family_payout)}",
        _money(benefits.monthly_family_payout),
    )
    formula_row(
        "Annual pension after withdrawal",
        "monthly pension after withdrawal * 12",
        f"{_money(benefits.monthly_payout_after_withdrawal)} * 12 = "
        f"{_money(benefits.annual_payout_after_withdrawal)}",
        _money(benefits.annual_payout_after_withdrawal),
    )

    section("One-time payments on the retirement date")
    formula_row(
        "UPS service-based lump sum",
        "last-drawn monthly emoluments (Basic Pay + DA) * 10% * completed six-month periods",
        f"{_money(last_drawn_emoluments)} * 10% * {completed_periods} = "
        f"{_money(benefits.lump_sum_payment)}",
        _money(benefits.lump_sum_payment),
    )
    gratuity_calculation = (
        "0 because qualifying service is below 60 months"
        if qualifying_months < 60
        else (
            f"min({_money(last_drawn_emoluments)} * 15 / 26 * "
            f"{qualifying_months // 12}, "
            f"{_money(last_drawn_emoluments)} * 16.5, INR 2,500,000) = "
            f"{_money(benefits.gratuity_payment)}"
        )
    )
    formula_row(
        "Gratuity",
        "0 below 60 months; otherwise min(last-drawn wages * 15 / 26 * completed years, emoluments * 16.5, INR 2,500,000)",
        gratuity_calculation,
        _money(benefits.gratuity_payment),
    )
    formula_row(
        "LAP days encashed",
        "min(LAP balance, 300)",
        f"min({lap_balance_days}, 300) = {benefits.lap_days_encashed} days",
        f"{benefits.lap_days_encashed} days",
    )
    formula_row(
        "LHAP days encashed",
        "min(LHAP balance, 300 - LAP days encashed)",
        f"min({lhap_balance_days}, 300 - {benefits.lap_days_encashed}) = "
        f"{benefits.lhap_days_encashed} days",
        f"{benefits.lhap_days_encashed} days",
    )
    formula_row(
        "LAP leave encashment",
        "last-drawn monthly emoluments * LAP days encashed / 30",
        f"{_money(last_drawn_emoluments)} * {benefits.lap_days_encashed} / 30 = "
        f"{_money(benefits.lap_encashment)}",
        _money(benefits.lap_encashment),
    )
    formula_row(
        "LHAP leave encashment",
        "(last-drawn monthly emoluments * 50%) * LHAP days encashed / 30",
        f"{_money(last_drawn_emoluments)} * 50% * "
        f"{benefits.lhap_days_encashed} / 30 = "
        f"{_money(benefits.lhap_encashment)}",
        _money(benefits.lhap_encashment),
    )
    formula_row(
        "Total leave encashment",
        "LAP leave encashment + LHAP leave encashment",
        f"{_money(benefits.lap_encashment)} + "
        f"{_money(benefits.lhap_encashment)} = "
        f"{_money(benefits.total_leave_encashment)}",
        _money(benefits.total_leave_encashment),
    )
    formula_row(
        "Leave days excluded by the 300-day cap",
        "max(0, LAP balance + LHAP balance - LAP days - LHAP days)",
        f"max(0, {lap_balance_days} + {lhap_balance_days} - "
        f"{benefits.lap_days_encashed} - {benefits.lhap_days_encashed}) = "
        f"{benefits.excluded_leave_days} days",
        f"{benefits.excluded_leave_days} days",
    )
    formula_row(
        "Total estimated one-time payments",
        "corpus withdrawal + UPS lump sum + gratuity + LAP encashment + LHAP encashment",
        (
            f"{_money(benefits.corpus_withdrawal_amount)} + "
            f"{_money(benefits.lump_sum_payment)} + "
            f"{_money(benefits.gratuity_payment)} + "
            f"{_money(benefits.lap_encashment)} + "
            f"{_money(benefits.lhap_encashment)} = "
            f"{_money(benefits.total_one_time_payments)}"
        ),
        _money(benefits.total_one_time_payments),
    )

    page.setFillColor(MID_GRAY)
    page.setFont("Helvetica", 7)
    page.drawString(
        margin,
        31,
        "Indicative estimate only; verify formulas and eligibility against current UPS rules. "
        "Page 2 of 2.",
    )
    page.save()
    return output.getvalue()
