#!/usr/bin/python

# Copyright: (c) 2026, Hetzner Cloud GmbH <info@hetzner-cloud.de>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import annotations

DOCUMENTATION = """
---
module: inference_token

short_description: Create and manage Inference Tokens in Hetzner.

description:
    - Create, update and delete Inference Tokens in Hetzner.
    - See the L(Inference Tokens documentation,https://docs.hetzner.cloud/reference/hetzner#tag/inference-tokens) for more details.
    - B(Experimental:) Support for the Inference API is experimental, breaking changes may occur within minor releases.
      See https://github.com/ansible-collections/hetzner.hcloud/issues/903 for more details.

author:
    - Jonas Lammler (@jooola)

options:
    id:
        description:
            - ID of the Inference Token to manage.
            - Required when updating the name of an existing Inference Token.
            - Only required if no Inference Token O(name) is given.
        type: int
    name:
        description:
            - Name of the Inference Token to manage.
            - Only required if no Inference Token O(id) is given, or the Inference Token does not exist.
            - Must be unique per Project.
        type: str
    inference_token_type:
        description:
            - ID or name of the Inference Token Type of the Inference Token.
            - Required if the Inference Token does not exist.
            - Cannot be changed after creation.
        type: str
        aliases: [type]
    cost_cap:
        description:
            - Monthly cost cap of the Inference Token.
            - Must not be set for an Inference Token Type of kind V(subscription).
        type: dict
        suboptions:
            net:
                description:
                    - Monthly cost cap without VAT, in the currency of the account (e.g. V("10.00")).
                type: str
                required: true
    labels:
        description:
            - User-defined labels (key-value pairs) for the Inference Token.
        type: dict
    state:
        description:
            - State of the Inference Token.
        default: present
        choices: [absent, present]
        type: str

notes:
    - The key of the Inference Token is only returned once, when the Inference Token is created.
      It cannot be retrieved again, make sure to store it in a safe place.

extends_documentation_fragment:
  - hetzner.hcloud.hcloud
"""

EXAMPLES = """
- name: Create an Inference Token
  hetzner.hcloud.inference_token:
    name: my-inference-token
    inference_token_type: usgb
    cost_cap:
      net: "100.00"
    labels:
      env: prod
    state: present
  register: output
  no_log: true

- name: Store the Inference Token key
  ansible.builtin.copy:
    content: "{{ output.hcloud_inference_token.key }}"
    dest: /etc/my-app/inference-token
    mode: "0600"
  when: output.hcloud_inference_token.key is defined
  no_log: true

- name: Update an Inference Token cost cap
  hetzner.hcloud.inference_token:
    name: my-inference-token
    cost_cap:
      net: "250.00"

- name: Rename an Inference Token
  hetzner.hcloud.inference_token:
    id: 658676205486081
    name: my-new-inference-token

- name: Delete an Inference Token
  hetzner.hcloud.inference_token:
    name: my-inference-token
    state: absent
"""

RETURN = """
hcloud_inference_token:
    description: Details about the Inference Token.
    returned: always
    type: dict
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
            sample: my-inference-token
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
        key:
            description: |
              Key of the Inference Token.

              Only returned once, when the Inference Token is created. It cannot be retrieved again.
            returned: when created
            type: str
            sample: hit_a1b2c3d4...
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


from ..module_utils import _inference_token
from ..module_utils._base import AnsibleHCloud, AnsibleModule
from ..module_utils._experimental import inference_experimental_warning
from ..module_utils._vendor.hcloud import HCloudException
from ..module_utils._vendor.hcloud.inference_token_types import InferenceTokenType
from ..module_utils._vendor.hcloud.inference_tokens import (
    BoundInferenceToken,
    InferenceTokenCostCap,
)


class AnsibleInferenceToken(AnsibleHCloud):
    represent = "inference_token"

    inference_token: BoundInferenceToken | None = None
    inference_token_key: str | None = None

    def __init__(self, module: AnsibleModule):
        inference_experimental_warning(module)
        super().__init__(module)

    def _prepare_result(self):
        if self.inference_token is None:
            return {}

        result = _inference_token.prepare_result(self.inference_token)

        if self.inference_token_key is not None:
            result["key"] = self.inference_token_key

        return result

    def _fetch(self):
        if (value := self.module.params.get("id")) is not None:
            self.inference_token = self.client.inference_tokens.get_by_id(value)
        else:
            self.inference_token = self.client.inference_tokens.get_by_name(self.module.params.get("name"))

    def _create(self):
        self.fail_on_invalid_params(
            required=["name", "inference_token_type"],
        )
        params = {
            "name": self.module.params.get("name"),
            "inference_token_type": InferenceTokenType(self.module.params.get("inference_token_type")),
        }

        if (value := self.module.params.get("cost_cap")) is not None:
            params["cost_cap"] = InferenceTokenCostCap.from_dict(value)

        if (value := self.module.params.get("labels")) is not None:
            params["labels"] = value

        if not self.module.check_mode:
            resp = self.client.inference_tokens.create(**params)
            self.inference_token = resp.inference_token
            self.inference_token_key = resp.key

        self._mark_as_changed()

    def _update(self):
        if (value := self.module.params.get("inference_token_type")) is not None:
            if not self.inference_token.inference_token_type.has_id_or_name(value):
                self.module.fail_json(
                    msg="The type of an existing Inference Token cannot be changed: "
                    f"{self.inference_token.inference_token_type.name} -> {value}"
                )

        params = {}

        if (value := self.module.params.get("name")) is not None and value != self.inference_token.name:
            self.fail_on_invalid_params(required=["id"])
            params["name"] = value

        if (value := self.module.params.get("labels")) is not None and value != self.inference_token.labels:
            params["labels"] = value

        if (value := self.module.params.get("cost_cap")) is not None:
            cost_cap = InferenceTokenCostCap.from_dict(value)
            if cost_cap != self.inference_token.cost_cap:
                params["cost_cap"] = cost_cap

        if params:
            if not self.module.check_mode:
                self.inference_token = self.inference_token.update(**params)
            self._mark_as_changed()

    def _delete(self):
        if not self.module.check_mode:
            self.inference_token.delete()

        self.inference_token = None
        self._mark_as_changed()

    def present(self):
        try:
            self._fetch()
            if self.inference_token is None:
                self._create()
            else:
                self._update()

        except HCloudException as exception:
            self.fail_json_hcloud(exception)

    def absent(self):
        try:
            self._fetch()
            if self.inference_token is None:
                return
            self._delete()

        except HCloudException as exception:
            self.fail_json_hcloud(exception)

    @classmethod
    def define_module(cls):
        return AnsibleModule(
            argument_spec=dict(
                id={"type": "int"},
                name={"type": "str"},
                inference_token_type={"type": "str", "aliases": ["type"]},
                cost_cap={
                    "type": "dict",
                    "options": dict(
                        net={"type": "str", "required": True},
                    ),
                },
                labels={"type": "dict"},
                state={
                    "choices": ["absent", "present"],
                    "default": "present",
                },
                **super().base_module_arguments(),
            ),
            required_one_of=[["id", "name"]],
            supports_check_mode=True,
        )


def main():
    module = AnsibleInferenceToken.define_module()
    o = AnsibleInferenceToken(module)

    match module.params.get("state"):
        case "absent":
            o.absent()
        case _:
            o.present()

    result = o.get_result()

    # Legacy return value naming pattern
    result["hcloud_inference_token"] = result.pop(o.represent)

    module.exit_json(**result)


if __name__ == "__main__":
    main()
