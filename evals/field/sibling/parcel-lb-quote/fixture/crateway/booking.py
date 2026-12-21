"""Requests to the long-haul carrier.

Their API takes a mass in kilograms or pounds with the unit beside it, and
answers with the same unit on the consignment note.
"""


def booking(parcel) -> dict:
    return {
        "reference": parcel.id,
        "consignee": {
            "name": parcel.recipient,
            "postcode": parcel.postcode,
            "country": parcel.country,
        },
        "mass": {"value": parcel.weight, "unit": parcel.unit},
        "dimensions": {
            "length": parcel.length_cm,
            "width": parcel.width_cm,
            "height": parcel.height_cm,
            "unit": "cm",
        },
    }
