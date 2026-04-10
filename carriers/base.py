import math
from dataclasses import dataclass, field
from .zones import get_zone


@dataclass
class ShipmentDetails:
    weight_lbs: float
    length_in: float
    width_in: float
    height_in: float
    origin_zip: str
    dest_zip: str
    is_residential: bool = True

    @property
    def dim_weight_139(self) -> float:
        """DIM weight using divisor 139 (USPS, UPS, FedEx domestic)."""
        return (self.length_in * self.width_in * self.height_in) / 139

    @property
    def dim_weight_166(self) -> float:
        """DIM weight using divisor 166 (some ground services)."""
        return (self.length_in * self.width_in * self.height_in) / 166

    @property
    def billable_weight(self) -> float:
        return max(self.weight_lbs, self.dim_weight_139)

    @property
    def cubic_size(self) -> float:
        return self.length_in * self.width_in * self.height_in

    @property
    def longest_side(self) -> float:
        return max(self.length_in, self.width_in, self.height_in)

    @property
    def girth(self) -> float:
        dims = sorted([self.length_in, self.width_in, self.height_in])
        return dims[2] + 2 * (dims[0] + dims[1])

    @property
    def length_plus_girth(self) -> float:
        dims = sorted([self.length_in, self.width_in, self.height_in])
        return dims[2] + 2 * (dims[0] + dims[1])


@dataclass
class RateQuote:
    carrier: str
    service: str
    price: float
    transit_days: str
    notes: str = ""
    base_rate: float = 0.0
    fuel_surcharge: float = 0.0
    residential_surcharge: float = 0.0
    other_surcharges: float = 0.0


def lookup_rate_table(table: dict[int, list[float]], zone: int, weight_lbs: float) -> float | None:
    """
    Look up a rate from a weight-breakpoint table.

    table format: {zone: [rate_at_1lb, rate_at_2lb, ..., rate_at_Nlb]}
    Weight is rounded up to the next integer pound.
    """
    if zone not in table:
        return None
    rates = table[zone]
    idx = max(0, math.ceil(weight_lbs) - 1)
    if idx >= len(rates):
        return None
    return rates[idx]


class BaseCarrier:
    name: str = "Base"

    @staticmethod
    def transit_range(lo: int, hi: int) -> str:
        lo, hi = min(lo, hi), max(lo, hi)
        if lo == hi:
            return f"{lo} days"
        return f"{lo}-{hi} days"

    @staticmethod
    def get_zone(origin_zip: str, dest_zip: str) -> int:
        return get_zone(origin_zip, dest_zip)

    # Keep old name for backward compatibility with app.py
    @staticmethod
    def estimate_zone(origin_zip: str, dest_zip: str) -> int:
        return get_zone(origin_zip, dest_zip)

    def get_rates(self, shipment: ShipmentDetails) -> list[RateQuote]:
        raise NotImplementedError
