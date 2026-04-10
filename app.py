import re
from flask import Flask, render_template, request, jsonify
from carriers import ALL_CARRIERS
from carriers.base import ShipmentDetails
from zipcode_lookup import lookup_zip, format_location

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/lookup_zip", methods=["GET"])
def api_lookup_zip():
    zip_code = request.args.get("zip", "").strip()
    if not re.match(r"^\d{5}$", zip_code):
        return jsonify({"valid": False, "error": "ZIP code must be 5 digits."}), 400
    info = lookup_zip(zip_code)
    if not info:
        return jsonify({"valid": False, "error": f"ZIP code {zip_code} not found."}), 404
    return jsonify({"valid": True, "city": info["city"], "state": info["state"], "zip": info["zip"]})


@app.route("/api/calculate", methods=["POST"])
def calculate():
    data = request.get_json()
    errors = []

    try:
        weight = float(data.get("weight", 0))
        if weight <= 0:
            errors.append("Weight must be greater than 0.")
    except (TypeError, ValueError):
        errors.append("Invalid weight value.")
        weight = 0

    try:
        length = float(data.get("length", 0))
        width = float(data.get("width", 0))
        height = float(data.get("height", 0))
        if any(d <= 0 for d in [length, width, height]):
            errors.append("All dimensions must be greater than 0.")
    except (TypeError, ValueError):
        errors.append("Invalid dimension values.")
        length = width = height = 0

    origin = data.get("origin_zip", "").strip()
    dest = data.get("dest_zip", "").strip()
    is_residential = data.get("is_residential", True)

    if not re.match(r"^\d{5}$", origin):
        errors.append("Origin ZIP code must be 5 digits.")
    if not re.match(r"^\d{5}$", dest):
        errors.append("Destination ZIP code must be 5 digits.")

    origin_info = lookup_zip(origin) if re.match(r"^\d{5}$", origin) else None
    dest_info = lookup_zip(dest) if re.match(r"^\d{5}$", dest) else None

    if re.match(r"^\d{5}$", origin) and not origin_info:
        errors.append(f"Origin ZIP code {origin} is not a valid US ZIP code.")
    if re.match(r"^\d{5}$", dest) and not dest_info:
        errors.append(f"Destination ZIP code {dest} is not a valid US ZIP code.")

    if errors:
        return jsonify({"error": errors}), 400

    shipment = ShipmentDetails(
        weight_lbs=weight,
        length_in=length,
        width_in=width,
        height_in=height,
        origin_zip=origin,
        dest_zip=dest,
        is_residential=bool(is_residential),
    )

    all_rates = []
    for carrier_cls in ALL_CARRIERS:
        carrier = carrier_cls()
        try:
            quotes = carrier.get_rates(shipment)
            for q in quotes:
                all_rates.append({
                    "carrier": q.carrier,
                    "service": q.service,
                    "price": q.price,
                    "transit_days": q.transit_days,
                    "notes": q.notes,
                    "base_rate": q.base_rate,
                    "fuel_surcharge": q.fuel_surcharge,
                    "residential_surcharge": q.residential_surcharge,
                    "other_surcharges": q.other_surcharges,
                })
        except Exception:
            pass

    all_rates.sort(key=lambda r: r["price"])

    return jsonify({
        "rates": all_rates,
        "shipment_info": {
            "weight_lbs": weight,
            "dimensions": f"{length} x {width} x {height} in",
            "billable_weight": round(shipment.billable_weight, 2),
            "dim_weight": round(shipment.dim_weight_139, 2),
            "origin_zip": origin,
            "origin_city": origin_info["city"],
            "origin_state": origin_info["state"],
            "origin_display": format_location(origin_info),
            "dest_zip": dest,
            "dest_city": dest_info["city"],
            "dest_state": dest_info["state"],
            "dest_display": format_location(dest_info),
            "estimated_zone": carrier_cls.estimate_zone(origin, dest),
            "is_residential": is_residential,
        },
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
