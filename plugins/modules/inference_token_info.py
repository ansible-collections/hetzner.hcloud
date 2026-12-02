#!/usr/bin/python

# Copyright: (c) 2026, Hetzner Cloud GmbH <info@hetzner-cloud.de>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import annotations

DOCUMENTATION = """
---
module: inference_token_info

short_description: Gather infos about Hetzner Inference Tokens.

description:
    - Gather infos about Hetzner Inference Tokens.
    - See the L(Inference Tokens documentation,https://docs.hetzner.cloud/reference/hetzner#tag/inference-tokens) for more details.
    - B(Experimental:) Support for the Inference API is experimental, breaking changes may occur within minor releases.
      See https://github.com/ansible-collections/hetzner.hcloud/issues/903 for more details.

author:
    - Jonas Lammler (@jooola)

options:
    id:
        description:
            - ID of the Inference Token to get.
            - If the ID is invalid, the module will fail.
        type: int
    name:
        description:
            - Name of the Inference Token to get.
        type: str
    label_selector:
        description:
            - Label selector to filter the Inference Tokens to get.
        type: str
    inference_token_type:
        description:
            - ID or name of the Inference Token Type to filter the Inference Tokens to get.
        type: str
        aliases: [type]

extends_documentation_fragment:
  - hetzner.hcloud.hcloud
"""

EXAMPLES = """
- name: Gather Inference Tokens infos
  hetzner.hcloud.inference_token_info:
  register: output

- name: Print the gathered infos
  debug:
    var: output.hcloud_inference_token_info

- name: Gather Inference Tokens infos using a label selector
  hetzner.hcloud.inference_token_info:
    label_selector: env=prod
  register: output

- name: Gather Inference Tokens infos of a specific Inference Token Type
  hetzner.hcloud.inference_token_info:
    inference_token_type: usgb
  register: output
"""

RETURN = """
hcloud_inference_token_info:
    description: List of Inference Tokens.
    returned: always
    type: list
    elements: dict
    contains:
        id:
            description: ID of the Inference Token.
            returned: always
            type: int
            sample: 658676205486081
        name:
            description: Name of the Inference Token.
            returned: always
            type: str
            sample: prod-chatbot
        labels:
            description: User-defined labels (key-value pairs) of the Inference Token.
            returned: always
            type: dict
            sample:
                env: prod
        inference_token_type:
            description: Name of the Inference Token Type of the Inference Token.
            returned: always
            type: str
            sample: usgb
        key_prefix:
            description: Start of the key of the Inference Token, V(hit_) followed by the next 8 characters.
            returned: always
            type: str
            sample: hit_a1b2c3d4
        cost_cap:
            description: |
              Monthly cost cap of the Inference Token without VAT (V(net)), in the currency of the account.

              V(null) for an Inference Token Type of kind V(subscription).
            returned: always
            type: dict
            sample: {"net": "100.00"}
        usage:
            description: Cost of the Inference Token in the current UTC month, without (V(net)) and with (V(gross)) VAT.
            returned: always
            type: dict
            sample: {"net": "5.5026", "gross": "6.5481"}
        created:
            description: Point in time when the Inference Token was created (in ISO-8601 format).
            returned: always
            type: str
            sample: "2026-09-14T08:12:33+00:00"
"""

from ansible.module_utils.basic import AnsibleModule

from ..module_utils import _inference_token
from ..module_utils._base import AnsibleHCloud
from ..module_utils._experimental import inference_experimental_warning
from ..module_utils._vendor.hcloud import HCloudException
from ..module_utils._vendor.hcloud.inference_token_types import InferenceTokenType
from ..module_utils._vendor.hcloud.inference_tokens import BoundInferenceToken


class AnsibleInferenceTokenInfo(AnsibleHCloud):
    represent = "inference_tokens"

    inference_tokens: list[BoundInferenceToken] | None = None

    def __init__(self, module: AnsibleModule):
        inference_experimental_warning(module)
        super().__init__(module)

    def _prepare_result(self):
        result = []
        for o in self.inference_tokens or []:
            if o is not None:
                result.append(_inference_token.prepare_result(o))
        return result

    def fetch(self):
        try:
            if (id_ := self.module.params.get("id")) is not None:
                self.inference_tokens = [self.client.inference_tokens.get_by_id(id_)]
            elif (name := self.module.params.get("name")) is not None:
                self.inference_tokens = [self.client.inference_tokens.get_by_name(name)]
            else:
                params = {}
                if (value := self.module.params.get("label_selector")) is not None:
                    params["label_selector"] = value
                if (value := self.module.params.get("inference_token_type")) is not None:
                    params["inference_token_type"] = InferenceTokenType(value)
                self.inference_tokens = self.client.inference_tokens.get_all(**params)

        except HCloudException as exception:
            self.fail_json_hcloud(exception)

    @classmethod
    def define_module(cls):
        return AnsibleModule(
            argument_spec=dict(
                id={"type": "int"},
                name={"type": "str"},
                label_selector={"type": "str"},
                inference_token_type={"type": "str", "aliases": ["type"]},
                **super().base_module_arguments(),
            ),
            supports_check_mode=True,
        )


def main():
    module = AnsibleInferenceTokenInfo.define_module()
    o = AnsibleInferenceTokenInfo(module)

    o.fetch()
    result = o.get_result()

    # Legacy return value naming pattern
    result["hcloud_inference_token_info"] = result.pop(o.represent)

    module.exit_json(**result)


if __name__ == "__main__":
    main()
