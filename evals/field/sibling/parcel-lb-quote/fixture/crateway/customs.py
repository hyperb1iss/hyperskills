"""Export declarations."""

from dataclasses import asdict

EU = {"AT", "BE", "DE", "DK", "ES", "FI", "FR", "IE", "IT", "LU", "NL", "PL", "PT", "SE"}


class NotNeeded(ValueError):
    pass


def declaration(parcels) -> dict:
    """One declaration for parcels that travel together. Customs takes masses in kg."""
    inside = [p.id for p in parcels if p.country in EU]
    if inside:
        raise NotNeeded(f"no declaration needed for {', '.join(inside)}")

    items = []
    for number, row in enumerate(map(asdict, parcels), start=1):
        items.append(
            {
                "line": number,
                "reference": row["id"],
                "description": row["contents"],
                "destination": row["country"],
                "grossMassKg": f"{row['weight']:.2f}",
                "valueEur": f"{row['value_eur']:.2f}",
            }
        )
    return {
        "items": items,
        "totalGrossMassKg": f"{sum(row.weight for row in parcels):.2f}",
        "totalValueEur": f"{sum(row.value_eur for row in parcels):.2f}",
    }
