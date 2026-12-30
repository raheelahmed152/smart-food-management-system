"""Donation matching shared by sequential and multiprocessing execution."""
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter


def _clean(value):
    return " ".join(str(value or "").strip().casefold().split())


def _deadline(value):
    if isinstance(value, datetime):
        return value
    raw = str(value or "").strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M",
                "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            pass
    raise ValueError("Invalid deadline format")


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance between two latitude/longitude points."""
    if any(v is None or v == "" for v in (lat1, lon1, lat2, lon2)):
        return None
    try:
        lat1, lon1, lat2, lon2 = map(float, (lat1, lon1, lat2, lon2))
    except (TypeError, ValueError):
        return None
    if not (-90 <= lat1 <= 90 and -90 <= lat2 <= 90 and
            -180 <= lon1 <= 180 and -180 <= lon2 <= 180):
        return None
    radius = 6371.0
    dlat, dlon = radians(lat2-lat1), radians(lon2-lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 2 * radius * atan2(sqrt(a), sqrt(1-a))


def _rejection_reason(donation, recipient, now=None):
    now = now or datetime.now()
    try:
        if _deadline(donation.get("deadline")) <= now:
            return "Donation deadline has passed."
    except (ValueError, TypeError):
        return "Invalid deadline; use YYYY-MM-DD HH:MM."
    if _clean(donation.get("category")) != _clean(recipient.get("category")):
        return "Category does not match."
    try:
        if float(donation.get("quantity")) < float(recipient.get("required_quantity")):
            return "Donation quantity is less than required quantity."
    except (TypeError, ValueError):
        return "Donation or required quantity is not a valid number."
    distance = haversine_km(donation.get("latitude"), donation.get("longitude"),
                            recipient.get("latitude"), recipient.get("longitude"))
    if distance is None:
        if not _clean(donation.get("city")) or _clean(donation.get("city")) != _clean(recipient.get("city")):
            return "Coordinates unavailable and city names do not match."
    elif distance > 50:
        return f"Recipient is {distance:.2f} km away (limit is 50 km)."
    return None


def match_one_donation(donation, recipients):
    found = []
    for recipient in recipients:
        if _rejection_reason(donation, recipient):
            continue
        distance = haversine_km(donation.get("latitude"), donation.get("longitude"),
                                recipient.get("latitude"), recipient.get("longitude"))
        distance_text = (f"{distance:.2f} km" if distance is not None
                         else "Same city (coordinates not provided)")
        found.append({
            "donation_id": donation["id"], "recipient_id": recipient["id"],
            "food_name": donation["food_name"], "recipient_name": recipient["name"],
            "category": donation["category"], "quantity": donation["quantity"],
            "distance_km": distance, "distance_text": distance_text,
            "reason": "Category and quantity match; collection deadline is still valid."
        })
    return found


def diagnose_no_matches(donations, recipients):
    """Return counts of the first rule that rejects each donation/recipient pair."""
    counts = {}
    for donation in donations:
        for recipient in recipients:
            reason = _rejection_reason(donation, recipient) or "Eligible"
            counts[reason] = counts.get(reason, 0) + 1
    return counts


def _process_chunk(args):
    donations, recipients = args
    output = []
    for donation in donations:
        output.extend(match_one_donation(donation, recipients))
    return output


def _chunks(items, n):
    n = max(1, min(n, len(items)))
    return [items[i::n] for i in range(n)]


def run_sequential(donations, recipients):
    start = perf_counter()
    result = []
    for donation in donations:
        result.extend(match_one_donation(donation, recipients))
    return result, perf_counter() - start


def run_parallel(donations, recipients, workers=2):
    if not donations:
        return [], 0.0
    workers = max(2, min(int(workers), len(donations)))
    chunks = _chunks(donations, workers)
    start = perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as executor:
        groups = list(executor.map(_process_chunk, [(chunk, recipients) for chunk in chunks]))
    result = [match for group in groups for match in group]
    return result, perf_counter() - start
