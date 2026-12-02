# Note that this module util is **PRIVATE** to the collection. It can have breaking changes at any time.
# Do not use this from other collections or standalone plugins/modules!

from __future__ import annotations

from ._vendor.hcloud.inference_models import (
    BoundInferenceModel,
    InferenceModelPricesUnits,
)
from ._vendor.hcloud.prices import (
    Price,
)


def prepare_result(o: BoundInferenceModel):
    return {
        "id": o.id,
        "name": o.name,
        "description": o.description,
        "category": o.category,
        "tasks": o.tasks,
        "quantization": o.quantization,
        "parameter_size": o.parameter_size,
        "context_size": o.context_size,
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
                "unbatched": prepare_result_prices_units(o.prices.unbatched),
                "batched": prepare_result_prices_units(o.prices.batched),
            }
        ),
    }


def prepare_result_prices_units(o: InferenceModelPricesUnits | None):
    if o is None:
        return None

    return {
        "input": prepare_result_price(o.input),
        "cached": prepare_result_price(o.cached),
        "output": prepare_result_price(o.output),
        "hours": prepare_result_price(o.hours),
    }


def prepare_result_price(o: Price | None):
    if o is None:
        return None
    return {"net": o.net, "gross": o.gross}
