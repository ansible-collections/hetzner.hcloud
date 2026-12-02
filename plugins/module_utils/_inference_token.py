# Note that this module util is **PRIVATE** to the collection. It can have breaking changes at any time.
# Do not use this from other collections or standalone plugins/modules!

from __future__ import annotations

from ._vendor.hcloud.inference_tokens import BoundInferenceToken


def prepare_result(o: BoundInferenceToken):
    return {
        "id": o.id,
        "name": o.name,
        "labels": o.labels,
        "inference_token_type": o.inference_token_type.name,
        "key_prefix": o.key_prefix,
        "cost_cap": (
            o.cost_cap
            and {
                "net": o.cost_cap.net,
            }
        ),
        "usage": (
            o.usage
            and {
                "net": o.usage.net,
                "gross": o.usage.gross,
            }
        ),
        "created": o.created and o.created.isoformat(),
    }
