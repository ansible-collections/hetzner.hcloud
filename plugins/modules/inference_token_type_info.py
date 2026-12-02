#!/usr/bin/python

# Copyright: (c) 2026, Hetzner Cloud GmbH <info@hetzner-cloud.de>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import annotations

DOCUMENTATION = """
---
module: inference_token_type_info

short_description: Gather infos about Hetzner Inference Token Types.

description:
    - Gather infos about available Hetzner Inference Token Types.
    - See the L(Inference Token Types documentation,https://docs.hetzner.cloud/reference/hetzner#tag/inference-token-types) for more details.
    - B(Experimental:) Support for the Inference API is experimental, breaking changes may occur within minor releases.
      See https://github.com/ansible-collections/hetzner.hcloud/issues/903 for more details.

author:
    - Jonas Lammler (@jooola)

options:
    id:
        description:
            - ID of the Inference Token Type to get.
            - If the ID is invalid, the module will fail.
        type: int
    name:
        description:
            - Name of the Inference Token Type to get.
        type: str

extends_documentation_fragment:
  - hetzner.hcloud.hcloud
"""

EXAMPLES = """
- name: Gather Inference Token Types infos
  hetzner.hcloud.inference_token_type_info:
  register: output

- name: Print the gathered infos
  debug:
    var: output.hcloud_inference_token_type_info
"""

RETURN = """
hcloud_inference_token_type_info:
    description: List of Inference Token Types.
    returned: always
    type: list
    elements: dict
    contains:
        id:
            description: ID of the Inference Token Type.
            returned: always
            type: int
            sample: 1
        name:
            description: Name of the Inference Token Type.
            returned: always
            type: str
            sample: usgb
        kind:
            description: |
              How an Inference Token of this type is billed.

              V(usage_based) tokens are billed per use of an Inference Model and take a cost cap.
              V(subscription) tokens are billed per hour they exist and take no cost cap.
            returned: always
            type: str
            choices: [usage_based, subscription]
            sample: usage_based
        description:
            description: Description of the Inference Token Type.
            returned: always
            type: str
            sample: Usage-based
        available:
            description: Whether Inference Tokens of this type can currently be created.
            returned: always
            type: bool
            sample: true
        deprecation:
            description: Deprecation details about the Inference Token Type.
            returned: when deprecated
            type: dict
            contains:
                announced:
                    description: Date when the deprecation was announced.
                    returned: success
                    type: str
                    sample: "2025-06-02T00:00:00Z"
                unavailable_after:
                    description: |
                      Date when the resource will stop being available.

                      The resource will be removed from the list endpoint, but details
                      about the resource can be fetched using its ID.
                    returned: success
                    type: str
                    sample: "2025-09-02T00:00:00Z"
        prices:
            description: Prices of the Inference Token Type, in the currency of the account.
            returned: always
            type: dict
            contains:
                hourly:
                    description: |
                      Price per hour an Inference Token of this type exists, without (V(net)) and with (V(gross)) VAT.

                      V(0) for kind V(usage_based), whose usage is billed per Inference Model.
                    returned: always
                    type: dict
                    sample: {"net": "0.0000", "gross": "0.0000"}
                monthly:
                    description: Estimated price per month (730 hours at the hourly price), without (V(net)) and with (V(gross)) VAT.
                    returned: always
                    type: dict
                    sample: {"net": "0.0000", "gross": "0.0000"}
"""

from ansible.module_utils.basic import AnsibleModule

from ..module_utils import _inference_token_type
from ..module_utils._base import AnsibleHCloud
from ..module_utils._experimental import inference_experimental_warning
from ..module_utils._vendor.hcloud import HCloudException
from ..module_utils._vendor.hcloud.inference_token_types import (
    BoundInferenceTokenType,
)


class AnsibleInferenceTokenTypeInfo(AnsibleHCloud):
    represent = "inference_token_types"

    inference_token_types: list[BoundInferenceTokenType] | None = None

    def __init__(self, module: AnsibleModule):
        inference_experimental_warning(module)
        super().__init__(module)

    def _prepare_result(self):
        result = []
        for o in self.inference_token_types or []:
            if o is not None:
                result.append(_inference_token_type.prepare_result(o))

        return result

    def fetch(self):
        try:
            if (id_ := self.module.params.get("id")) is not None:
                self.inference_token_types = [self.client.inference_token_types.get_by_id(id_)]
            elif (name := self.module.params.get("name")) is not None:
                self.inference_token_types = [self.client.inference_token_types.get_by_name(name)]
            else:
                self.inference_token_types = self.client.inference_token_types.get_all()

        except HCloudException as exception:
            self.fail_json_hcloud(exception)

    @classmethod
    def define_module(cls):
        return AnsibleModule(
            argument_spec=dict(
                id={"type": "int"},
                name={"type": "str"},
                **super().base_module_arguments(),
            ),
            supports_check_mode=True,
        )


def main():
    module = AnsibleInferenceTokenTypeInfo.define_module()
    o = AnsibleInferenceTokenTypeInfo(module)

    o.fetch()
    result = o.get_result()

    # Legacy return value naming pattern
    result["hcloud_inference_token_type_info"] = result.pop(o.represent)

    module.exit_json(**result)


if __name__ == "__main__":
    main()
