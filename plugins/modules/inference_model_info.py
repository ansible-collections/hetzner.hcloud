#!/usr/bin/python

# Copyright: (c) 2026, Hetzner Cloud GmbH <info@hetzner-cloud.de>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import annotations

DOCUMENTATION = """
---
module: inference_model_info

short_description: Gather infos about Hetzner Inference Models.

description:
    - Gather infos about available Hetzner Inference Models.
    - See the L(Inference Models documentation,https://docs.hetzner.cloud/reference/hetzner#tag/inference-models) for more details.
    - B(Experimental:) Support for the Inference API is experimental, breaking changes may occur within minor releases.
      See https://github.com/ansible-collections/hetzner.hcloud/issues/903 for more details.

author:
    - Jonas Lammler (@jooola)

options:
    id:
        description:
            - ID of the Inference Model to get.
            - If the ID is invalid, the module will fail.
        type: int
    name:
        description:
            - Name of the Inference Model to get.
        type: str

extends_documentation_fragment:
  - hetzner.hcloud.hcloud
"""

EXAMPLES = """
- name: Gather Inference Models infos
  hetzner.hcloud.inference_model_info:
  register: output

- name: Print the gathered infos
  debug:
    var: output.hcloud_inference_model_info

- name: Gather Inference Model infos by name
  hetzner.hcloud.inference_model_info:
    name: zai-org/GLM-5.3
  register: output
"""

RETURN = """
hcloud_inference_model_info:
    description: List of Inference Models.
    returned: always
    type: list
    elements: dict
    contains:
        id:
            description: ID of the Inference Model.
            returned: always
            type: int
            sample: 3
        name:
            description: Name of the Inference Model. Use it verbatim as the model in an inference request.
            returned: always
            type: str
            sample: zai-org/GLM-5.3
        description:
            description: Display name of the Inference Model.
            returned: always
            type: str
            sample: GLM 5.3
        category:
            description: Category of the Inference Model.
            returned: always
            type: str
            sample: public
        tasks:
            description: Tasks of the Inference Model.
            returned: when known
            type: list
            elements: str
            sample: [chat, code]
        quantization:
            description: Quantization of the Inference Model.
            returned: when known
            type: str
            sample: NVFP4
        parameter_size:
            description: Parameter size of the Inference Model as a label.
            returned: when known
            type: str
            sample: 753B
        context_size:
            description: Context window of the Inference Model in tokens.
            returned: when known
            type: int
            sample: 1048576
        deprecation:
            description: Deprecation details about the Inference Model.
            returned: when deprecated
            type: dict
            contains:
                announced:
                    description: Date when the deprecation was announced.
                    returned: always
                    type: str
                    sample: "2025-06-02T00:00:00Z"
                unavailable_after:
                    description: |
                      Date when the resource will stop being available.

                      The resource will be removed from the list endpoint, but details
                      about the resource can be fetched using its ID.
                    returned: always
                    type: str
                    sample: "2025-09-02T00:00:00Z"
        prices:
            description: |
              Prices of the Inference Model for unbatched and batched requests, in the currency of the account.

              Each price contains a V(net) (without VAT) and a V(gross) (with VAT) value. A price
              is V(null) if the Inference Model is not billed for this unit.
            returned: always
            type: dict
            contains:
                unbatched:
                    description: Prices for unbatched requests.
                    returned: always
                    type: dict
                    contains:
                        input:
                            description: Price per 1,000,000 prompt tokens not served from cache.
                            returned: always
                            type: dict
                            sample: {"net": "1.0000", "gross": "1.1900"}
                        cached:
                            description: Price per 1,000,000 prompt tokens served from cache.
                            returned: always
                            type: dict
                            sample: {"net": "0.0500", "gross": "0.0595"}
                        output:
                            description: Price per 1,000,000 completion tokens.
                            returned: always
                            type: dict
                            sample: {"net": "0.6000", "gross": "0.7140"}
                        hours:
                            description: Price per hour of audio.
                            returned: always
                            type: dict
                            sample: null
                batched:
                    description: Prices for batched requests.
                    returned: always
                    type: dict
                    contains:
                        input:
                            description: Price per 1,000,000 prompt tokens not served from cache.
                            returned: always
                            type: dict
                            sample: {"net": "0.5000", "gross": "0.5950"}
                        cached:
                            description: Price per 1,000,000 prompt tokens served from cache.
                            returned: always
                            type: dict
                            sample: {"net": "0.0250", "gross": "0.0298"}
                        output:
                            description: Price per 1,000,000 completion tokens.
                            returned: always
                            type: dict
                            sample: {"net": "0.3000", "gross": "0.3570"}
                        hours:
                            description: Price per hour of audio.
                            returned: always
                            type: dict
                            sample: null
"""

from ansible.module_utils.basic import AnsibleModule

from ..module_utils import _inference_model
from ..module_utils._base import AnsibleHCloud
from ..module_utils._experimental import inference_experimental_warning
from ..module_utils._vendor.hcloud import HCloudException
from ..module_utils._vendor.hcloud.inference_models import (
    BoundInferenceModel,
)


class AnsibleInferenceModelInfo(AnsibleHCloud):
    represent = "inference_models"

    inference_models: list[BoundInferenceModel] | None = None

    def __init__(self, module: AnsibleModule):
        inference_experimental_warning(module)
        super().__init__(module)

    def _prepare_result(self):
        result = []
        for o in self.inference_models or []:
            if o is not None:
                result.append(_inference_model.prepare_result(o))

        return result

    def fetch(self):
        try:
            if (id_ := self.module.params.get("id")) is not None:
                self.inference_models = [self.client.inference_models.get_by_id(id_)]
            elif (name := self.module.params.get("name")) is not None:
                self.inference_models = [self.client.inference_models.get_by_name(name)]
            else:
                self.inference_models = self.client.inference_models.get_all()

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
    module = AnsibleInferenceModelInfo.define_module()
    o = AnsibleInferenceModelInfo(module)

    o.fetch()
    result = o.get_result()

    # Legacy return value naming pattern
    result["hcloud_inference_model_info"] = result.pop(o.represent)

    module.exit_json(**result)


if __name__ == "__main__":
    main()
