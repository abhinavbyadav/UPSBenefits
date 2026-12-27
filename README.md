# UPS Retirement Benefits Calculator

A Streamlit calculator for estimating retirement benefits under India's Unified
Pension Scheme (UPS). Enter monthly pay, qualifying service, LAP/LHAP leave
balances, and corpus to estimate ongoing pension and one-time retirement
payments. The optional corpus withdrawal is selectable with a synchronized
slider and numeric field, up to 60%. After calculating, download a PDF summary
with the optional name, visual comparisons of monthly and one-time benefits,
and a second page listing formulas with the entered values and results.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## Deploy on Streamlit Community Cloud

1. Push this repository to a GitHub account you can access.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/).
3. Select **Create app**, choose this repository and branch, and set the main
   file path to `app.py`.
4. Deploy. Streamlit Cloud installs the dependency from `requirements.txt`.

## Calculation assumptions

- For at least 10 years of qualifying service, the assured monthly payout is
  estimated as 50% of average monthly basic pay over the final 12 months,
  proportionate to service below 25 years and capped at 25 years.
- The estimate applies the ₹10,000 monthly minimum payout after at least 10
  years of qualifying service.
- The indicative family payout is 60% of the estimated assured payout.
- The optional corpus withdrawal is calculated as the selected percentage of
  the entered individual corpus. The estimated monthly assured payout is
  reduced by the same percentage; the family payout is calculated from this
  adjusted amount.
- The UPS lump sum is estimated as 1/10 of monthly emoluments (last basic pay
  plus dearness allowance) for each completed six-month period of qualifying
  service.
- Gratuity is estimated as last-drawn monthly wages × 15 ÷ 26 × completed
  years of service, with a minimum five years of qualifying service, a
  16.5-month-emoluments cap, and a ₹25 lakh cap.
- Leave encashment uses last-drawn monthly emoluments (Basic Pay + DA): LAP is
  paid at 1/30 per day. LHAP is paid at 1/30 per day of half of the
  last-drawn monthly emoluments. The calculator counts LAP first and considers
  no more than 300 combined days.
- These are estimates for superannuation. Dearness relief, taxes, individual
  service-record adjustments, and other exit cases are excluded. Confirm final
  benefits and applicable ceilings against current rules and your department's
  records.
- The app displays ongoing monthly pension separately from one-time retirement
  date payments. The latter include the selected corpus withdrawal, UPS
  service-based lump sum, gratuity, and leave encashment.

## Tests

```bash
python -m unittest
```
