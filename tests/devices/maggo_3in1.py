"""Anker MagGo 3-in-1 wireless charger tests."""

import pytest

from SolixBLE import ClockFormat, DisplayTimeout, WorkMode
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
    pytest.param(
        MagGo3in1,
        "set_screen_brightness",
        [0],
        [("4204", "a10121a2020100")],
        id="maggo_3in1_screen_brightness_0",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_brightness",
        [60],
        [("4204", "a10121a202013c")],
        id="maggo_3in1_screen_brightness_60",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_brightness",
        [100],
        [("4204", "a10121a2020164")],
        id="maggo_3in1_screen_brightness_100",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_brightness",
        [-1],
        ValueError,
        id="maggo_3in1_screen_brightness_negative",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_brightness",
        [101],
        ValueError,
        id="maggo_3in1_screen_brightness_too_high",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_timeout",
        [DisplayTimeout.S30],
        [("4203", "a10121a2020100")],
        id="maggo_3in1_screen_timeout_30s",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_timeout",
        [DisplayTimeout.S60],
        [("4203", "a10121a2020101")],
        id="maggo_3in1_screen_timeout_1m",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_timeout",
        [DisplayTimeout.S300],
        [("4203", "a10121a2020103")],
        id="maggo_3in1_screen_timeout_5m",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_timeout",
        [DisplayTimeout.S1800],
        [("4203", "a10121a2020104")],
        id="maggo_3in1_screen_timeout_30m",
    ),
    pytest.param(
        MagGo3in1,
        "set_screen_timeout",
        [DisplayTimeout.S20],
        ValueError,
        id="maggo_3in1_screen_timeout_unsupported",
    ),
    pytest.param(
        MagGo3in1,
        "set_clock_display",
        [True],
        [("4207", "a10121a2020101")],
        id="maggo_3in1_clock_display_on",
    ),
    pytest.param(
        MagGo3in1,
        "set_clock_display",
        [False],
        [("4207", "a10121a2020100")],
        id="maggo_3in1_clock_display_off",
    ),
    pytest.param(
        MagGo3in1,
        "set_clock_theme",
        [1],
        [("4207", "a10121a3020100a4050401000000")],
        id="maggo_3in1_clock_theme_1",
    ),
    pytest.param(
        MagGo3in1,
        "set_clock_theme",
        [2],
        [("4207", "a10121a3020100a4050402000000")],
        id="maggo_3in1_clock_theme_2",
    ),
    pytest.param(
        MagGo3in1,
        "set_clock_theme",
        [4],
        ValueError,
        id="maggo_3in1_clock_theme_out_of_range",
    ),
    pytest.param(
        MagGo3in1,
        "set_clock_format",
        [ClockFormat.TWELVE_HOUR],
        [("4207", "a10121a5020100")],
        id="maggo_3in1_clock_format_12h",
    ),
    pytest.param(
        MagGo3in1,
        "set_clock_format",
        [ClockFormat.TWENTY_FOUR_HOUR],
        [("4207", "a10121a5020101")],
        id="maggo_3in1_clock_format_24h",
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
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_screen_brightness",
        [60],
        "ff09280003000f420457e9b883d85d9f32fd5b0fc3140ecc19838fcf7f7eeff3b545a163aaf06248",
        id="maggo_3in1_screen_brightness_60",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_screen_brightness",
        [100],
        "ff09280003000f420457e9b883d85dc732fd5b0fc3140ee3b1e9853db41302e705c492844ae58aa2",
        id="maggo_3in1_screen_brightness_100",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_screen_timeout",
        [DisplayTimeout.S300],
        "ff09280003000f420357e9b883d85da032fd5b0fc3140ee0224f940faee9ff81179565c646fe9453",
        id="maggo_3in1_screen_timeout_5m",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_screen_timeout",
        [DisplayTimeout.S1800],
        "ff09280003000f420357e9b883d85da732fd5b0fc3140e1bda38faa201226f8eb7c57e2fcaff7675",
        id="maggo_3in1_screen_timeout_30m",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_clock_display",
        [True],
        "ff09280003000f420757e9b883d85da232fd5b0fc3140e2bdfdb66a707d8f23361756f802efe0ea2",
        id="maggo_3in1_clock_display_on",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_clock_display",
        [False],
        "ff09280003000f420757e9b883d85da332fd5b0fc3140e4e21111ff3534074ea5a056aa31afe4358",
        id="maggo_3in1_clock_display_off",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_clock_theme",
        [1],
        "ff092f0003000f420757e9b882d85da368fd5ce1baa1679a3719f1e323301d14f241b68a28a774239a374aa84b40c9",
        id="maggo_3in1_clock_theme_1",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_clock_theme",
        [2],
        "ff092f0003000f420757e9b882d85da368fd5ce2baa1679a3719f1e32330053ad299fd9902a5a10d587d1e244d7ee7",
        id="maggo_3in1_clock_theme_2",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_clock_theme",
        [3],
        "ff092f0003000f420757e9b882d85da368fd5ce3baa1679a3719f1e323300d20cd2e3b681b5bede8e644d25fb09402",
        id="maggo_3in1_clock_theme_3",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_clock_format",
        [ClockFormat.TWELVE_HOUR],
        "ff09280003000f420757e9b884d85da332fd5b0fc3140e328cbed4635ce024f1b3896b418fe62afc",
        id="maggo_3in1_clock_format_12h",
    ),
    pytest.param(
        MagGo3in1,
        NEGOTIATION_RESPONSES_PRIME,
        "set_clock_format",
        [ClockFormat.TWENTY_FOUR_HOUR],
        "ff09280003000f420757e9b884d85da232fd5b0fc3140e577274ad370878a22888f96e62bbe66706",
        id="maggo_3in1_clock_format_24h",
    ),
]
