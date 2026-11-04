# Shipping Rate Calculator

Multi-carrier shipping rate comparison tool for individual shippers. Compare estimated rates across **USPS**, **UPS**, **FedEx**, and **DHL** by entering package weight, dimensions, and ZIP codes.

## Features

- **4 carriers**: USPS, UPS, FedEx, DHL with all major domestic service levels
- **Dimensional weight**: Automatically calculates billable weight (actual vs DIM)
- **Zone estimation**: Approximates shipping zone from origin/destination ZIP codes
- **Filter & sort**: Filter by carrier, sort by price, speed, or carrier name
- **Flat rate detection**: USPS flat-rate box eligibility shown when applicable
- **Surcharge awareness**: Large package and oversize surcharges calculated automatically

## Quick Start

### 1. Install dependencies

```bash
cd shipping_calculator
pip install -r requirements.txt
```

### 2. Run the application

```bash
python app.py
```

### 3. Open in browser

Navigate to **http://localhost:5000**

## How It Works

Enter your shipment details:

| Field            | Description                        |
|------------------|------------------------------------|
| Origin ZIP       | 5-digit US ZIP code of sender      |
| Destination ZIP  | 5-digit US ZIP code of recipient   |
| Weight (lbs)     | Actual package weight in pounds    |
| Length (in)       | Longest side of the package        |
| Width (in)       | Second longest side                |
| Height (in)      | Shortest side                      |

The calculator returns estimated rates for all available services across all carriers, sorted by price. Each result shows the carrier, service name, estimated price, and transit time.

## Service Levels Included

| Carrier | Services |
|---------|----------|
| USPS    | Ground Advantage, Priority Mail, Priority Mail Express, Flat Rate boxes |
| UPS     | Ground, 3-Day Select, 2nd Day Air, Next Day Air Saver, Next Day Air |
| FedEx   | Ground, Ground Economy, Express Saver, 2Day, Standard Overnight, Priority Overnight |
| DHL     | Parcel Ground, Parcel Expedited, Express Domestic |

## Project Structure

```
shipping_calculator/
├── app.py                  # Flask application & API endpoint
├── requirements.txt        # Python dependencies
├── carriers/
│   ├── __init__.py         # Carrier registry
│   ├── base.py             # Base classes (ShipmentDetails, RateQuote)
│   ├── usps.py             # USPS rate estimator
│   ├── ups.py              # UPS rate estimator
│   ├── fedex.py            # FedEx rate estimator
│   └── dhl.py              # DHL rate estimator
├── templates/
│   └── index.html          # Frontend HTML
└── static/
    ├── style.css           # Styles
    └── script.js           # Frontend logic
```

## Extending with Live API Rates

Each carrier module in `carriers/` can be extended to call real carrier APIs. Override the `get_rates()` method and add your API credentials:

- **USPS**: [Web Tools API](https://www.usps.com/business/web-tools-apis/)
- **UPS**: [UPS Developer Kit](https://www.ups.com/upsdeveloperkit)
- **FedEx**: [FedEx Web Services](https://www.fedex.com/us/developer/)
- **DHL**: [DHL Express API](https://developer.dhl.com/)

## Notes

- Rates are **estimates** based on published retail rate structures
- Actual rates may differ due to negotiated discounts, fuel surcharges, and rate updates
- Zone estimation uses a simplified ZIP-prefix distance model
- For production use, integrate with official carrier APIs for real-time quotes

## Rate Data Currency

Rate data is calibrated to reflect the following published effective dates
(last refreshed Nov 4, 2026):

| Carrier | Base tables | Multipliers applied | Fuel surcharge as of |
|---------|-------------|---------------------|----------------------|
| USPS    | Jan 19, 2025 | GRI ×1.059 + temp ×1.08 (expires Jan 17, 2027) | N/A |
| UPS     | Dec 27, 2024 | GRI ×1.059 (Dec 22, 2025) | Week of Nov 2, 2026 (30.25% ground / 34.25% air) |
| FedEx   | Jan 6, 2025 | GRI ×1.059 (Jan 5, 2026) | Week of Nov 2, 2026 (29.25% ground / 33.25% express) |
| DHL     | 2025 rate card | GRI ×1.059 (Jan 1, 2026) | Nov 1-30, 2026 ($0.32/lb domestic) |

### Upcoming changes to apply

| Date | Change | What to edit |
|------|--------|--------------|
| **Dec 21, 2026** | UPS 2027 GRI +5.9%; Additional Handling min billable weight 40→50 lb | `carriers/ups.py`: bump `GRI_MULTIPLIER` to `1.121` |
| **Jan 4, 2027** | FedEx 2027 GRI +5.9% | `carriers/fedex.py`: bump `GRI_MULTIPLIER` to `1.121` |
| **Jan 17, 2027** | USPS temporary +8% expires | `carriers/usps.py`: set `TEMP_SURCHARGE = 1.00` |

Fuel surcharges (UPS/FedEx weekly, DHL monthly) drift continuously and
should be refreshed periodically — they're the single biggest driver of
quote accuracy. Check:
- UPS: [ups.com/us/en/support/shipping-support/shipping-costs-rates/fuel-surcharges.page](https://www.ups.com/us/en/support/shipping-support/shipping-costs-rates/fuel-surcharges.page)
- FedEx: [fedex.com/en-us/shipping/fuel-surcharge.html](https://www.fedex.com/en-us/shipping/fuel-surcharge.html)
- DHL: [dhl.com/us-en/home/ecommerce/business-help-center/surcharge-policies.html](https://www.dhl.com/us-en/home/ecommerce/business-help-center/surcharge-policies.html)

To refresh, edit the `GRI_MULTIPLIER` and fuel-surcharge constants at the
top of each carrier module in `carriers/`. The underlying weight/zone
tables can be left in place — the multiplier scales them.
