from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from plugins.module_utils._vendor.hcloud import HCloudException
from plugins.modules.load_balancer_network import AnsibleHCloudLoadBalancerNetwork


@pytest.fixture()
def lb_network(module):
    module.check_mode = False
    module.params.update(
        {
            "load_balancer": "my-lb",
            "network": "my-network",
            "ip": None,
            "ip_range": None,
            "state": "present",
        }
    )

    instance = AnsibleHCloudLoadBalancerNetwork(module)
    instance.hcloud_network = MagicMock(name="network")
    instance.hcloud_load_balancer = MagicMock(name="load_balancer")
    instance.hcloud_load_balancer_network = MagicMock(name="private_net")
    instance.hcloud_load_balancer_network.network = instance.hcloud_network
    return instance


def test_attach_waits_with_extended_timeout(lb_network):
    action = MagicMock()
    lb_network.hcloud_load_balancer.attach_to_network.return_value = action
    lb_network.hcloud_load_balancer.private_net_for.return_value = MagicMock()

    lb_network._attach()

    lb_network.hcloud_load_balancer.attach_to_network.assert_called_once_with(
        network=lb_network.hcloud_network,
    )
    action.wait_until_finished.assert_called_once_with(max_retries=62)
    assert lb_network.result["changed"] is True


def test_attach_passes_optional_ip_and_ip_range(lb_network):
    lb_network.module.params["ip"] = "10.0.0.2"
    lb_network.module.params["ip_range"] = "10.0.0.0/24"
    action = MagicMock()
    lb_network.hcloud_load_balancer.attach_to_network.return_value = action
    lb_network.hcloud_load_balancer.private_net_for.return_value = MagicMock()

    lb_network._attach()

    lb_network.hcloud_load_balancer.attach_to_network.assert_called_once_with(
        network=lb_network.hcloud_network,
        ip="10.0.0.2",
        ip_range="10.0.0.0/24",
    )
    action.wait_until_finished.assert_called_once_with(max_retries=62)
    assert lb_network.result["changed"] is True


def test_attach_check_mode_skips_api_call(lb_network):
    lb_network.module.check_mode = True

    lb_network._attach()

    lb_network.hcloud_load_balancer.attach_to_network.assert_not_called()
    assert lb_network.result["changed"] is True


def test_detach_waits_with_extended_timeout(lb_network):
    action = MagicMock()
    lb_network.hcloud_load_balancer.detach_from_network.return_value = action
    lb_network.hcloud_load_balancer.private_net_for.return_value = None

    lb_network._detach()

    lb_network.hcloud_load_balancer.detach_from_network.assert_called_once_with(
        lb_network.hcloud_network,
    )
    action.wait_until_finished.assert_called_once_with(max_retries=62)
    assert lb_network.result["changed"] is True


def test_detach_check_mode_skips_api_call(lb_network):
    lb_network.module.check_mode = True

    lb_network._detach()

    lb_network.hcloud_load_balancer.detach_from_network.assert_not_called()
    assert lb_network.result["changed"] is True


def test_attach_handles_hcloud_exception(lb_network):
    action = MagicMock()
    action.wait_until_finished.side_effect = HCloudException("timeout")
    lb_network.hcloud_load_balancer.attach_to_network.return_value = action

    lb_network._attach()

    lb_network.module.fail_json.assert_called_once()


def test_detach_handles_hcloud_exception(lb_network):
    action = MagicMock()
    action.wait_until_finished.side_effect = HCloudException("timeout")
    lb_network.hcloud_load_balancer.detach_from_network.return_value = action

    lb_network._detach()

    lb_network.module.fail_json.assert_called_once()
