# Note that this module util is **PRIVATE** to the collection. It can have breaking changes at any time.
# Do not use this from other collections or standalone plugins/modules!

from __future__ import annotations

from ._vendor.hcloud.inference_token_types import BoundInferenceTokenType


def prepare_result(o: BoundInferenceTokenType):
    return {
        "id": o.id,
        "name": o.name,
        "kind": o.kind,
        "description": o.description,
        "available": o.available,
        "deprecation": (
            o.deprecation
            and {
                "announced": o.deprecation.announced.isoformat(),
                "unavailable_after": o.deprecation.unavailable_after.isoformat(),
            }
        ),
        "prices": (
            o.prices
            and {
                "hourly": {
                    "net": o.prices.hourly.net,
                    "gross": o.prices.hourly.gross,
                },
                "monthly": {
                    "net": o.prices.monthly.net,
                    "gross": o.prices.monthly.gross,
                },
            }
        ),
    }
