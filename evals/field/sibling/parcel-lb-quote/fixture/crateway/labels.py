"""Text for the sticker printer."""

# Working conditions rule for the depot: from this many kilos it takes two people.
TWO_PEOPLE_FROM = 23


def label(parcel) -> str:
    lines = [
        parcel.recipient.upper(),
        f"{parcel.postcode}  {parcel.country}",
        "",
        f"{parcel.id}  {parcel.shop}",
    ]
    if parcel.weight >= TWO_PEOPLE_FROM:
        lines.append("*** LIFT WITH TWO ***")
    return "\n".join(lines)


def slip(parcel) -> str:
    """The packing slip. The recipient checks it against the shop's order mail,
    so everything on it is what the shop entered."""
    return "\n".join(
        [
            f"{parcel.shop}",
            f"Packed for {parcel.recipient}",
            "",
            f"  {parcel.contents}",
            f"  {parcel.weight:g} {parcel.unit}",
            "",
            f"Parcel {parcel.id}. Something missing? Contact {parcel.shop}.",
        ]
    )
