import streamlit as st

from benefits import calculate_benefits
from report import create_benefits_pdf


def sync_withdrawal_input_from_slider() -> None:
    st.session_state["corpus_withdrawal_input"] = st.session_state[
        "corpus_withdrawal_slider"
    ]


def sync_withdrawal_slider_from_input() -> None:
    st.session_state["corpus_withdrawal_slider"] = st.session_state[
        "corpus_withdrawal_input"
    ]


def format_rupees(amount: float) -> str:
    return f"₹{amount:,.0f}"


st.set_page_config(
    page_title="UPS Retirement Benefits Calculator",
    page_icon="📊",
    layout="wide",
)

st.title("UPS Retirement Benefits Calculator")
st.caption(
    "Estimate one-time retirement-date payments separately from the monthly "
    "pension expected from your retirement date onwards."
)

beneficiary_name = st.text_input(
    "Name (optional)",
    max_chars=80,
    help="Use Latin characters for the name to render correctly in the PDF.",
)

st.subheader("Your details")
pay_col, service_col = st.columns(2)

with pay_col:
    average_basic_pay = st.number_input(
        "Average monthly basic pay (last 12 months, ₹)",
        min_value=0.0,
        value=80_000.0,
        step=1_000.0,
        help="Use the average basic pay for the 12 months immediately before retirement.",
    )
    last_drawn_emoluments = st.number_input(
        "Last-drawn monthly emoluments (Basic Pay + DA, ₹)",
        min_value=0.0,
        value=127_500.0,
        step=1_000.0,
        help="Enter only last-drawn Basic Pay plus Dearness Allowance.",
    )

with service_col:
    service_years = st.number_input(
        "Qualifying service (years)",
        min_value=0,
        max_value=60,
        value=25,
        step=1,
    )
    service_months = st.number_input(
        "Additional qualifying service (months)",
        min_value=0,
        max_value=11,
        value=0,
        step=1,
    )
    lap_balance_days = st.number_input(
        "LAP leave balance (days)",
        min_value=0,
        max_value=300,
        value=0,
        step=1,
    )
    lhap_balance_days = st.number_input(
        "LHAP leave balance (days)",
        min_value=0,
        max_value=300,
        value=0,
        step=1,
    )

st.info(
    "The estimate assumes retirement on superannuation. Leave encashment considers "
    "up to 300 days combined, using LAP first. Other exit cases may follow different rules."
)

st.subheader("Optional corpus withdrawal")
corpus_col, withdrawal_slider_col, withdrawal_input_col = st.columns(3)

with corpus_col:
    corpus_amount = st.number_input(
        "Individual corpus at retirement (₹)",
        min_value=0.0,
        value=0.0,
        step=10_000.0,
        help="Enter the corpus amount from which you plan to take a lump-sum withdrawal.",
    )

with withdrawal_slider_col:
    st.slider(
        "Corpus withdrawal (%) — maximum 60%",
        min_value=0,
        max_value=60,
        step=1,
        key="corpus_withdrawal_slider",
        on_change=sync_withdrawal_input_from_slider,
    )

with withdrawal_input_col:
    st.number_input(
        "Corpus withdrawal percentage (%)",
        min_value=0,
        max_value=60,
        step=1,
        key="corpus_withdrawal_input",
        on_change=sync_withdrawal_slider_from_input,
    )

st.caption(
    "The selected percentage determines the one-time corpus withdrawal and reduces "
    "the estimated monthly pension by the same percentage."
)

submitted = st.button("Calculate benefits", type="primary")

if submitted:
    benefits = calculate_benefits(
        average_basic_pay=average_basic_pay,
        last_drawn_emoluments=last_drawn_emoluments,
        service_years=service_years,
        service_months=service_months,
        lap_balance_days=lap_balance_days,
        lhap_balance_days=lhap_balance_days,
        corpus_amount=corpus_amount,
        corpus_withdrawal_percent=st.session_state["corpus_withdrawal_input"],
    )

    st.divider()
    st.header("Monthly pension from the retirement date onwards")
    if not benefits.eligible:
        st.warning(
            "The entered service is below 10 years, so this estimate does not show "
            "an assured monthly payout or the UPS minimum payout."
        )
    else:
        st.success(
            "Estimated monthly pension after the selected withdrawal: "
            f"**{format_rupees(benefits.monthly_payout_after_withdrawal)}**"
        )

    before_col, reduction_col, after_col, family_col = st.columns(4)
    before_col.metric(
        "Monthly pension before withdrawal",
        format_rupees(benefits.monthly_assured_payout),
    )
    reduction_col.metric(
        f"Reduction ({benefits.corpus_withdrawal_percent}%)",
        f"−{format_rupees(benefits.monthly_payout_reduction)}",
    )
    after_col.metric(
        "Monthly pension after withdrawal",
        format_rupees(benefits.monthly_payout_after_withdrawal),
    )
    family_col.metric(
        "Indicative monthly family payout",
        format_rupees(benefits.monthly_family_payout),
        help=(
            "60% of the estimated monthly pension after withdrawal; "
            "dearness relief is not included."
        ),
    )
    st.caption(
        "Estimated annual pension after withdrawal: "
        f"{format_rupees(benefits.annual_payout_after_withdrawal)} "
        "(dearness relief not included)."
    )

    st.header("One-time payments on the retirement date")
    corpus_result_col, ups_lump_sum_col, gratuity_col = st.columns(3)
    corpus_result_col.metric(
        f"Corpus withdrawal ({benefits.corpus_withdrawal_percent}%)",
        format_rupees(benefits.corpus_withdrawal_amount),
        help="Selected percentage of the individual corpus entered above.",
    )
    ups_lump_sum_col.metric(
        "UPS service-based lump sum",
        format_rupees(benefits.lump_sum_payment),
        help=(
            "1/10 of last-drawn monthly emoluments (Basic Pay + DA) "
            "for each completed six-month period of qualifying service."
        ),
    )
    gratuity_col.metric(
        "Estimated gratuity",
        format_rupees(benefits.gratuity_payment),
        help=(
            "Last-drawn monthly wages × 15 ÷ 26 × completed years of service, "
            "subject to service and amount limits."
        ),
    )

    lap_col, lhap_col, leave_total_col = st.columns(3)
    lap_col.metric(
        f"LAP leave encashment ({benefits.lap_days_encashed} days)",
        format_rupees(benefits.lap_encashment),
        help="LAP days are valued at 1/30 of last-drawn monthly emoluments per day.",
    )
    lhap_col.metric(
        f"LHAP leave encashment ({benefits.lhap_days_encashed} days)",
        format_rupees(benefits.lhap_encashment),
        help="LHAP days are valued at half of the last-drawn monthly Basic Pay + DA.",
    )
    leave_total_col.metric(
        "Total leave encashment",
        format_rupees(benefits.total_leave_encashment),
    )
    st.metric(
        "Estimated total one-time payments",
        format_rupees(benefits.total_one_time_payments),
        help=(
            "Corpus withdrawal + UPS service-based lump sum + gratuity "
            "+ LAP and LHAP leave encashment."
        ),
    )

    with st.expander("Calculation details and assumptions"):
        st.write(
            f"- Qualifying service: **{benefits.qualifying_months} months** "
            f"({benefits.completed_six_month_periods} completed six-month periods)."
        )
        st.write(
            f"- UPS payout factor: **{benefits.payout_factor:.1%}** "
            "(service capped at 25 years for this calculation)."
        )
        st.write(
            "- Assured payout before corpus withdrawal: 50% of the entered "
            "12-month average basic pay, adjusted for qualifying service; at least "
            "₹10,000 per month after 10 years of qualifying service."
        )
        st.write(
            f"- Corpus withdrawal: **{benefits.corpus_withdrawal_percent}%** of "
            f"**{format_rupees(corpus_amount)}** = "
            f"**{format_rupees(benefits.corpus_withdrawal_amount)}** as a one-time payment."
        )
        st.write(
            f"- Monthly pension reduction: **{format_rupees(benefits.monthly_payout_reduction)}** "
            f"({benefits.corpus_withdrawal_percent}%), leaving "
            f"**{format_rupees(benefits.monthly_payout_after_withdrawal)} per month**."
        )
        st.write(
            "- Indicative family payout: 60% of the adjusted monthly pension. "
            "Dearness relief is not included."
        )
        st.write(
            "- The UPS service-based lump sum, gratuity, and leave encashment "
            "are separate one-time payments; they are not the optional corpus withdrawal."
        )
        st.write(
            "- Gratuity: last-drawn monthly wages × 15 ÷ 26 × completed years "
            "of service, for at least five years of qualifying service; "
            "capped at 16.5 times monthly emoluments and ₹25 lakh."
        )
        st.write(
            f"- Leave days encashed: **{benefits.lap_days_encashed} LAP** first, "
            f"then **{benefits.lhap_days_encashed} LHAP**, up to 300 days combined. "
            f"**{benefits.excluded_leave_days} days** exceed the cap and are excluded."
        )
        st.write(
            "- Leave encashment: LAP is 1/30 of last-drawn monthly emoluments "
            "(Basic Pay + DA) per day; LHAP is 1/30 of half of that monthly emoluments per day."
        )

    st.download_button(
        "Download estimate",
        data=(
            "UPS Retirement Benefits Estimate\n"
            f"Qualifying service: {benefits.qualifying_months} months\n"
            f"Monthly pension before withdrawal: {format_rupees(benefits.monthly_assured_payout)}\n"
            f"Corpus withdrawal: {benefits.corpus_withdrawal_percent}% "
            f"({format_rupees(benefits.corpus_withdrawal_amount)})\n"
            f"Monthly pension after withdrawal: "
            f"{format_rupees(benefits.monthly_payout_after_withdrawal)}\n"
            f"Indicative monthly family payout: {format_rupees(benefits.monthly_family_payout)}\n"
            f"UPS service-based lump sum: {format_rupees(benefits.lump_sum_payment)}\n"
            f"Estimated gratuity: {format_rupees(benefits.gratuity_payment)}\n"
            f"LAP encashment ({benefits.lap_days_encashed} days): "
            f"{format_rupees(benefits.lap_encashment)}\n"
            f"LHAP encashment ({benefits.lhap_days_encashed} days): "
            f"{format_rupees(benefits.lhap_encashment)}\n"
            f"Total leave encashment: {format_rupees(benefits.total_leave_encashment)}\n"
            f"Leave days excluded by 300-day cap: {benefits.excluded_leave_days}\n"
            f"Estimated total one-time payments: "
            f"{format_rupees(benefits.total_one_time_payments)}\n"
            "Estimate only; excludes dearness relief and taxes.\n"
        ),
        file_name="ups-retirement-estimate.txt",
        mime="text/plain",
    )
    try:
        pdf_report = create_benefits_pdf(
            name=beneficiary_name,
            benefits=benefits,
            average_basic_pay=average_basic_pay,
            last_drawn_emoluments=last_drawn_emoluments,
            corpus_amount=corpus_amount,
            lap_balance_days=lap_balance_days,
            lhap_balance_days=lhap_balance_days,
        )
    except ValueError as error:
        st.error(f"Could not create the PDF report: {error}")
    else:
        st.download_button(
            "Download PDF benefits report",
            data=pdf_report,
            file_name="ups-retirement-benefits-report.pdf",
            mime="application/pdf",
        )

st.divider()
st.caption(
    "This calculator provides indicative estimates, not an official benefit "
    "determination or financial advice. Rules, service records, and applicable "
    "ceilings may change the actual amounts. Dearness relief and taxes are not "
    "included; confirm entitlements with your department."
)
