"""Anker MagGo 3-in-1 wireless charger tests."""

import pytest

from SolixBLE import WorkMode
from SolixBLE.devices.maggo_3in1 import MagGo3in1
from tests.const import NEGOTIATION_RESPONSES_PRIME

########################
# Test device commands #
########################

# These tests are for sending commands to the device and making sure the
# correct calls are made to the command sending functions and errors are
# raised where appropriate. See test_send_command() in test_commands.py.

MAGGO_3IN1_TEST_COMMANDS = [
    pytest.param(
        MagGo3in1,
        "_post_connect",
        [],
        [("4200", "a10121")],
        id="maggo_3in1_subscribe",
    ),
    pytest.param(
        MagGo3in1,
        "set_work_mode",
        [WorkMode.BOOST],
        [("4206", "a10121a2020100")],
        id="maggo_3in1_work_mode_boost",
    ),
    pytest.param(
        MagGo3in1,
        "set_work_mode",
        [WorkMode.ICE],
        [("4206", "a10121a2020101")],
        id="maggo_3in1_work_mode_ice",
    ),
    pytest.param(
        MagGo3in1,
        "set_work_mode",
        [WorkMode.SLEEP],
        [("4206", "a10121a2020102")],
        id="maggo_3in1_work_mode_sleep",
    ),
    pytest.param(
        MagGo3in1,
        "set_work_mode",
        [WorkMode.UNKNOWN],
        ValueError,
        id="maggo_3in1_work_mode_unknown",
    ),
]

############################
# Test device commands E2E #
############################

# These tests end-to-end tests check that the correct bytes are sent
# by the command. See test_send_command_e2e() in test_commands.py.

MAGGO_3IN1_TEST_COMMANDS_E2E = [
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_work_mode",
        [WorkMode.BOOST],
        "ff09280003000f420657e9b883d85da332fd5b0fc3140e4e21111ff3534074ea5a056aa31afe4359",
        id="maggo_3in1_work_mode_boost",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_work_mode",
        [WorkMode.ICE],
        "ff09280003000f420657e9b883d85da232fd5b0fc3140e2bdfdb66a707d8f23361756f802efe0ea3",
        id="maggo_3in1_work_mode_ice",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_work_mode",
        [WorkMode.SLEEP],
        "ff09280003000f420657e9b883d85da132fd5b0fc3140e85dc85ed5bfa7179582ce560e572fed9ac",
        id="maggo_3in1_work_mode_sleep",
    ),
]
