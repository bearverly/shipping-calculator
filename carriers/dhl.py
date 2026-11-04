"""
DHL eCommerce rate estimator.

Base tables in this module reflect the DHL eCommerce Americas 2025 Rate
Card. DHL raised base rates ~5.9% effective Jan 1, 2026, applied here
via GRI_MULTIPLIER. DHL also restructured its domestic fuel surcharge
on May 30, 2026 from a base-rate percentage to a per-pound tiered
model; the value below reflects that new structure.

Sources:
- DHL eCommerce 2026 rate announcement (Jan 1, 2026)
- DHL Domestic Fuel Surcharge Table, effective May 30, 2026
- DHL eCommerce Surcharge Policies page

TODO (structural, not covered by scaling):
- Effective Aug 1, 2026, DHL eCommerce applies dimensional weight
  (divisor 139) to all domestic ground parcels under 70 lbs.
  The rest of the app already uses billable_weight (max of actual
  and DIM/139), so this module already respects DIM.
"""
import math
from .base import BaseCarrier, ShipmentDetails, RateQuote, lookup_rate_table


class DHLCarrier(BaseCarrier):
    name = "DHL"

    MAX_WEIGHT = 70
    MAX_LENGTH = 60
    MAX_LENGTH_PLUS_GIRTH = 130

    # Cumulative multiplier from base tables (2025) through Jan 1, 2026 (+5.9%).
    GRI_MULTIPLIER = 1.059

    # Per-pound domestic fuel surcharge (restructured May 30, 2026).
    # DHL eCommerce updates this monthly on the 1st, based on the
    # two-month-lagged national on-highway diesel price.
    # Value below is for Nov 1-30, 2026.
    # See dhl.com/us-en/home/ecommerce/business-help-center/surcharge-policies
    FUEL_PER_LB = 0.32

    # DHL eCommerce Parcel Ground 2025 rates (zones 1-8, 1-70 lbs)
    PARCEL_GROUND = {
        1: [5.25,5.25,5.25,5.25,5.90,5.90,5.90,5.90,5.90,5.90,
            6.78,6.78,7.35,7.82,8.22,8.58,8.92,9.22,9.58,9.95,
            10.28,10.58,10.88,11.18,11.48,11.78,12.05,12.32,12.58,12.85,
            13.12,13.38,13.62,13.88,14.12,14.38,14.62,14.88,15.12,15.38,
            15.62,15.88,16.12,16.38,16.62,16.85,17.08,17.32,17.55,17.78,
            18.02,18.25,18.48,18.72,18.95,19.18,19.42,19.65,19.88,20.12,
            20.35,20.58,20.82,21.05,21.28,21.52,21.75,21.98,22.22,22.45],
        2: [5.48,5.48,5.48,5.48,6.22,6.22,6.22,6.22,6.22,6.22,
            7.18,7.18,7.85,8.38,8.85,9.28,9.68,10.05,10.48,10.92,
            11.32,11.68,12.05,12.42,12.78,13.12,13.48,13.82,14.15,14.52,
            14.85,15.18,15.52,15.85,16.18,16.52,16.85,17.18,17.52,17.85,
            18.18,18.52,18.85,19.18,19.52,19.85,20.18,20.52,20.85,21.18,
            21.52,21.85,22.18,22.52,22.85,23.18,23.52,23.85,24.18,24.52,
            24.85,25.18,25.52,25.85,26.18,26.52,26.85,27.18,27.52,27.85],
        3: [5.95,5.95,5.95,5.95,6.85,6.85,6.85,6.85,6.85,6.85,
            8.05,8.05,8.85,9.48,10.02,10.52,10.98,11.42,11.92,12.42,
            12.88,13.32,13.72,14.12,14.52,14.92,15.28,15.65,16.02,16.42,
            16.78,17.15,17.52,17.88,18.25,18.62,18.98,19.35,19.72,20.08,
            20.45,20.82,21.18,21.55,21.92,22.28,22.65,23.02,23.38,23.75,
            24.12,24.48,24.85,25.22,25.58,25.95,26.32,26.68,27.05,27.42,
            27.78,28.15,28.52,28.88,29.25,29.62,29.98,30.35,30.72,31.08],
        4: [6.58,6.58,6.58,6.58,7.75,7.75,7.75,7.75,7.75,7.75,
            9.18,9.18,10.12,10.88,11.55,12.18,12.78,13.32,13.92,14.55,
            15.12,15.65,16.15,16.65,17.12,17.58,18.02,18.48,18.92,19.38,
            19.82,20.28,20.72,21.18,21.62,22.08,22.52,22.98,23.42,23.88,
            24.32,24.78,25.22,25.68,26.12,26.55,26.98,27.42,27.85,28.28,
            28.72,29.15,29.58,30.02,30.45,30.88,31.32,31.75,32.18,32.62,
            33.05,33.48,33.92,34.35,34.78,35.22,35.65,36.08,36.52,36.95],
        5: [7.28,7.28,7.28,7.28,8.78,8.78,8.78,8.78,8.78,8.78,
            10.62,10.62,11.82,12.78,13.62,14.38,15.08,15.72,16.42,17.18,
            17.85,18.48,19.08,19.68,20.25,20.82,21.35,21.88,22.42,22.98,
            23.52,24.05,24.58,25.12,25.65,26.18,26.72,27.25,27.78,28.32,
            28.85,29.38,29.92,30.45,30.98,31.52,32.05,32.58,33.12,33.65,
            34.18,34.72,35.25,35.78,36.32,36.85,37.38,37.92,38.45,38.98,
            39.52,40.05,40.58,41.12,41.65,42.18,42.72,43.25,43.78,44.32],
        6: [8.12,8.12,8.12,8.12,10.05,10.05,10.05,10.05,10.05,10.05,
            12.35,12.35,13.82,15.05,16.12,17.08,17.98,18.82,19.72,20.68,
            21.52,22.32,23.08,23.82,24.52,25.22,25.88,26.55,27.22,27.92,
            28.58,29.25,29.92,30.58,31.25,31.92,32.58,33.25,33.92,34.58,
            35.25,35.92,36.58,37.25,37.92,38.58,39.25,39.92,40.58,41.25,
            41.92,42.58,43.25,43.92,44.58,45.25,45.92,46.58,47.25,47.92,
            48.58,49.25,49.92,50.58,51.25,51.92,52.58,53.25,53.92,54.58],
        7: [9.08,9.08,9.08,9.08,11.48,11.48,11.48,11.48,11.48,11.48,
            14.28,14.28,16.02,17.48,18.78,19.98,21.08,22.08,23.18,24.35,
            25.38,26.35,27.28,28.18,29.02,29.85,30.65,31.42,32.18,32.98,
            33.75,34.52,35.28,36.05,36.82,37.58,38.35,39.12,39.88,40.65,
            41.42,42.18,42.95,43.72,44.48,45.25,46.02,46.78,47.55,48.32,
            49.08,49.85,50.62,51.38,52.15,52.92,53.68,54.45,55.22,55.98,
            56.75,57.52,58.28,59.05,59.82,60.58,61.35,62.12,62.88,63.65],
        8: [10.02,10.02,10.02,10.02,12.98,12.98,12.98,12.98,12.98,12.98,
            16.42,16.42,18.48,20.18,21.68,23.05,24.32,25.52,26.78,28.15,
            29.35,30.48,31.55,32.58,33.55,34.52,35.42,36.32,37.22,38.18,
            39.08,39.98,40.88,41.78,42.68,43.58,44.48,45.38,46.28,47.18,
            48.08,48.98,49.88,50.78,51.68,52.58,53.48,54.38,55.28,56.18,
            57.08,57.98,58.88,59.78,60.68,61.58,62.48,63.38,64.28,65.18,
            66.08,66.98,67.88,68.78,69.68,70.58,71.48,72.38,73.28,74.18],
    }

    # DHL Parcel Expedited - approx 1.6x Ground rates
    EXPEDITED_MULTIPLIER = 1.58

    # DHL Express Domestic (1-2 day) - approx 3.5x Ground for lighter, 3.0x for heavier
    EXPRESS_MULTIPLIER_LIGHT = 3.50  # under 10 lbs
    EXPRESS_MULTIPLIER_HEAVY = 3.00  # 10+ lbs

    GROUND_TRANSIT = {1:(3,5),2:(3,6),3:(4,7),4:(5,8),5:(5,8),6:(6,9),7:(6,10),8:(7,10)}
    EXPEDITED_TRANSIT = {1:(2,3),2:(2,4),3:(3,4),4:(3,5),5:(3,5),6:(4,5),7:(4,6),8:(4,6)}

    def get_rates(self, s: ShipmentDetails) -> list[RateQuote]:
        rates = []
        zone = self.get_zone(s.origin_zip, s.dest_zip)

        if s.weight_lbs > self.MAX_WEIGHT:
            return rates
        if s.longest_side > self.MAX_LENGTH:
            return rates
        if s.length_plus_girth > self.MAX_LENGTH_PLUS_GIRTH:
            return rates

        w = s.billable_weight
        # Fuel is per billable pound, minimum 1 lb.
        fuel = round(max(1.0, w) * self.FUEL_PER_LB, 2)

        base = lookup_rate_table(self.PARCEL_GROUND, zone, w)
        if base is not None:
            base = round(base * self.GRI_MULTIPLIER, 2)
            total = round(base + fuel, 2)
            glo, ghi = self.GROUND_TRANSIT.get(zone, (5, 8))
            rates.append(RateQuote(
                carrier="DHL", service="DHL Parcel Ground",
                price=total, transit_days=self.transit_range(glo, ghi),
                base_rate=base, fuel_surcharge=fuel,
            ))

            exp_base = round(base * self.EXPEDITED_MULTIPLIER, 2)
            total = round(exp_base + fuel, 2)
            elo, ehi = self.EXPEDITED_TRANSIT.get(zone, (3, 5))
            rates.append(RateQuote(
                carrier="DHL", service="DHL Parcel Expedited",
                price=total, transit_days=self.transit_range(elo, ehi),
                base_rate=exp_base, fuel_surcharge=fuel,
            ))

            mult = self.EXPRESS_MULTIPLIER_LIGHT if w <= 10 else self.EXPRESS_MULTIPLIER_HEAVY
            expr_base = round(base * mult, 2)
            total = round(expr_base + fuel, 2)
            rates.append(RateQuote(
                carrier="DHL", service="DHL Express Domestic",
                price=total, transit_days="1-2 days",
                base_rate=expr_base, fuel_surcharge=fuel,
            ))

        return rates
