"""Anker MagGo 3-in-1 Wireless Charger model.

.. moduleauthor:: radzio <469111+radzio@users.noreply.github.com>

"""

from ..const import DEFAULT_METADATA_FLOAT
from ..prime_device import PrimeDevice
from ..states import ClockFormat, DisplayTimeout, PortStatus, WorkMode

#: Command sent after connecting to start the telemetry stream. Like the
#: C1000G2, this charger streams nothing until it receives this subscribe
#: command.
CMD_SUBSCRIBE = "4200"

PARAMETERS_SUBSCRIBE = {
    "a1": {
        "value": "21",
    },
}

#: Command that sets the charger's work mode (a2 type 1, value = mode byte).
CMD_WORK_MODE = "4206"

#: Parameters of the work mode command. The timestamp (fe) is added by
#: :meth:`SolixBLEDevice._send_command`.
PARAMETERS_WORK_MODE = {
    "a1": {
        "value": "21",
    }, "a2": {
        "type": 1,
        "value": lambda mode: mode.value.to_bytes(
            length=1,
            byteorder="big",
            signed=False,
        ),
    },
}

#: Command that sets the screen brightness (a2 type 1, value = percent).
CMD_SCREEN_BRIGHTNESS = "4204"

PARAMETERS_SCREEN_BRIGHTNESS = {
    "a1": {
        "value": "21",
    }, "a2": {
        "type": 1,
        "value": lambda brightness: brightness.to_bytes(
            length=1,
            byteorder="big",
            signed=False,
        ),
    },
}

#: Command that sets the idle period after which the screen turns off
#: (a2 type 1, value = :class:`DisplayTimeout` wire code).
CMD_SCREEN_TIMEOUT = "4203"

PARAMETERS_SCREEN_TIMEOUT = {
    "a1": {
        "value": "21",
    }, "a2": {
        "type": 1,
        "value": lambda timeout: SCREEN_TIMEOUT_CODES[timeout].to_bytes(
            length=1,
            byteorder="big",
            signed=False,
        ),
    },
}

#: Display timeout wire codes of the screen timeout command. The charger uses
#: short enum codes rather than seconds; code 2 is not offered by the app.
SCREEN_TIMEOUT_CODES: dict[DisplayTimeout, int] = {
    DisplayTimeout.S30: 0,
    DisplayTimeout.S60: 1,
    DisplayTimeout.S300: 3,
    DisplayTimeout.S1800: 4,
}

#: Command that updates clock display settings. The same command carries the
#: display toggle (a2), the theme (a3/a4) and the clock format (a5).
CMD_CLOCK_SETTINGS = "4207"

PARAMETERS_CLOCK_DISPLAY = {
    "a1": {
        "value": "21",
    }, "a2": {
        "type": 1,
        "value": lambda enabled: int(enabled).to_bytes(
            length=1,
            byteorder="big",
            signed=False,
        ),
    },
}

PARAMETERS_CLOCK_THEME = {
    "a1": {
        "value": "21",
    }, "a3": {
        "type": 1,
        "value": b"\x00",
    }, "a4": {
        "type": 4,
        "value": lambda theme: theme.to_bytes(
            length=4,
            byteorder="little",
            signed=False,
        ),
    },
}

PARAMETERS_CLOCK_FORMAT = {
    "a1": {
        "value": "21",
    }, "a5": {
        "type": 1,
        "value": lambda clock_format: clock_format.value.to_bytes(
            length=1,
            byteorder="big",
            signed=False,
        ),
    },
}


class MagGo3in1(PrimeDevice):
    """
    Anker MagGo 3-in-1 Wireless Charger.

    Use this class to connect and monitor the 3-in-1 wireless charging station
    (phone MagSafe pad, Apple Watch puck and earbuds pad). This model is also
    known as the A25x7.

    .. note::
       :collapsible: closed

       Reverse-engineered from BLE captures. Like the C1000G2 it uses the same
       encryption and telemetry framing as the other Prime devices, but it
       streams nothing until it receives a subscribe command (``4200``);
       telemetry then arrives on command ``4300``.

       The three wireless pads live in TLV parameters ``a2``/``a3``/``a4``, each
       eight bytes with the ``04 <status> <2b> <2b> <power LE>`` per-port shape
       used by the Prime chargers. Per-pad power was confirmed on hardware (an
       Apple Watch charging at 2.85 W read ``a2[6:8]`` little-endian ``0x011d``
       = 285). The two intermediate fields per pad are present but their scaling
       was not confidently confirmed for the wireless pads, so only power and
       status are exposed. The report carries no dedicated total field (``a5``
       is a constant ``04ffff`` and ``a6``/``fe`` are zeros), so ``power_out``
       is computed as the sum of the three pads.
    """

    #: This charger only reports telemetry on command ``4300``.
    _TELEMETRY_COMMANDS: tuple[str, ...] = ("4300",)

    #: The charger accepts a mid-session ``x022`` clock sync (verified live:
    #: a timestamped frame moves the display clock without reconnecting).
    SUPPORTS_CLOCK_SYNC = True

    async def _post_connect(self) -> None:
        """Subscribe to telemetry once connected.

        The charger streams no telemetry until it receives this command, so we
        send it after every (re)connection.
        """
        await self._send_command(
            cmd=CMD_SUBSCRIBE,
            parameters=PARAMETERS_SUBSCRIBE,
        )

    @property
    def pad_1(self) -> PortStatus:
        """Wireless pad 1 status.

        :returns: Status of pad 1.
        """
        return PortStatus(self._parse_int("a2", begin=1, end=2))

    @property
    def pad_1_power(self) -> float:
        """Wireless pad 1 power (W).

        :returns: Power delivered by pad 1 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        return self._parse_int("a2", begin=6, end=8) / 100.0

    @property
    def pad_1_voltage(self) -> float:
        """Wireless pad 1 voltage (V).

        The charger reports a nominal 5 V even on an empty pad; like the
        mobile app, 0 is reported when the pad is not connected.

        :returns: Voltage of pad 1 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        if self.pad_1 is PortStatus.NOT_CONNECTED:
            return 0.0
        return self._parse_int("a2", begin=2, end=4) / 100.0

    @property
    def pad_1_current(self) -> float:
        """Wireless pad 1 current (A).

        :returns: Current of pad 1 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        if self.pad_1 is PortStatus.NOT_CONNECTED:
            return 0.0
        return self._parse_int("a2", begin=4, end=6) / 100.0

    @property
    def pad_2(self) -> PortStatus:
        """Wireless pad 2 status.

        :returns: Status of pad 2.
        """
        return PortStatus(self._parse_int("a3", begin=1, end=2))

    @property
    def pad_2_power(self) -> float:
        """Wireless pad 2 power (W).

        :returns: Power delivered by pad 2 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        return self._parse_int("a3", begin=6, end=8) / 100.0

    @property
    def pad_2_voltage(self) -> float:
        """Wireless pad 2 voltage (V).

        The charger reports a nominal 5 V even on an empty pad; like the
        mobile app, 0 is reported when the pad is not connected.

        :returns: Voltage of pad 2 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        if self.pad_2 is PortStatus.NOT_CONNECTED:
            return 0.0
        return self._parse_int("a3", begin=2, end=4) / 100.0

    @property
    def pad_2_current(self) -> float:
        """Wireless pad 2 current (A).

        :returns: Current of pad 2 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        if self.pad_2 is PortStatus.NOT_CONNECTED:
            return 0.0
        return self._parse_int("a3", begin=4, end=6) / 100.0

    @property
    def pad_3(self) -> PortStatus:
        """Wireless pad 3 status.

        :returns: Status of pad 3.
        """
        return PortStatus(self._parse_int("a4", begin=1, end=2))

    @property
    def pad_3_power(self) -> float:
        """Wireless pad 3 power (W).

        :returns: Power delivered by pad 3 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        return self._parse_int("a4", begin=6, end=8) / 100.0

    @property
    def pad_3_voltage(self) -> float:
        """Wireless pad 3 voltage (V).

        The charger reports a nominal 5 V even on an empty pad; like the
        mobile app, 0 is reported when the pad is not connected.

        :returns: Voltage of pad 3 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        if self.pad_3 is PortStatus.NOT_CONNECTED:
            return 0.0
        return self._parse_int("a4", begin=2, end=4) / 100.0

    @property
    def pad_3_current(self) -> float:
        """Wireless pad 3 current (A).

        :returns: Current of pad 3 or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        if self.pad_3 is PortStatus.NOT_CONNECTED:
            return 0.0
        return self._parse_int("a4", begin=4, end=6) / 100.0

    @property
    def power_out(self) -> float:
        """Total Power Out (watts).

        The telemetry report has no dedicated total field, so this is computed
        as the sum of the three per-pad power values.

        :returns: Total power out or default float value.
        """
        if self._data is None:
            return DEFAULT_METADATA_FLOAT
        return round(self.pad_1_power + self.pad_2_power + self.pad_3_power, 2)

    async def set_work_mode(self, mode: WorkMode) -> None:
        """Set the charger's work mode.

        Modes: ``WorkMode.BOOST`` (0), ``WorkMode.ICE`` (1) and
        ``WorkMode.SLEEP`` (2). The device acknowledges the command but does
        not report the mode back, so callers should track the last value set.

        :param mode: The work mode to select.
        :raises ValueError: If requested mode is invalid.
        :raises ConnectionError: If not connected to the device.
        :raises BleakError: If command transmission fails.
        """
        if mode is WorkMode.UNKNOWN:
            raise ValueError("You cannot set the work mode to unknown")
        await self._send_command(
            cmd=CMD_WORK_MODE,
            parameters=PARAMETERS_WORK_MODE,
            mode=mode,
        )

    async def set_screen_brightness(self, brightness: int) -> None:
        """Set the screen brightness percentage.

        The device acknowledges the command but does not report the brightness
        back, so callers should track the last value set.

        :param brightness: Brightness as a percentage, 0 to 100.
        :raises ValueError: If the brightness is out of range.
        :raises ConnectionError: If not connected to the device.
        :raises BleakError: If command transmission fails.
        """
        if not 0 <= brightness <= 100:
            raise ValueError("Brightness must be between 0 and 100")
        await self._send_command(
            cmd=CMD_SCREEN_BRIGHTNESS,
            parameters=PARAMETERS_SCREEN_BRIGHTNESS,
            brightness=brightness,
        )

    async def set_screen_timeout(self, timeout: DisplayTimeout) -> None:
        """Set how long the screen stays on after it receives no input.

        Only the timeouts the charger offers are accepted: 30 seconds, one
        minute, five minutes and thirty minutes. The device acknowledges the
        command but does not report the timeout back, so callers should track
        the last value set.

        :param timeout: The idle period before the screen turns off.
        :raises ValueError: If the timeout is not supported by the charger.
        :raises ConnectionError: If not connected to the device.
        :raises BleakError: If command transmission fails.
        """
        if timeout not in SCREEN_TIMEOUT_CODES:
            raise ValueError(f"Unsupported screen timeout '{timeout}'")
        await self._send_command(
            cmd=CMD_SCREEN_TIMEOUT,
            parameters=PARAMETERS_SCREEN_TIMEOUT,
            timeout=timeout,
        )

    async def set_clock_display(self, enabled: bool) -> None:
        """Enable or disable the clock display.

        When enabled, the screen shows the clock face (with the theme and
        format below) instead of staying blank after the screen timeout
        period. The device acknowledges the command but does not report the
        setting back, so callers should track the last value set.

        :param enabled: Whether the clock display should be shown.
        :raises ConnectionError: If not connected to the device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(
            cmd=CMD_CLOCK_SETTINGS,
            parameters=PARAMETERS_CLOCK_DISPLAY,
            enabled=enabled,
        )

    async def set_clock_theme(self, theme: int) -> None:
        """Select the clock display theme.

        The charger and the mobile app only offer three themes. The device
        acknowledges the command but does not report the theme back, so
        callers should track the last value set.

        :param theme: Theme number, 1 to 3.
        :raises ValueError: If the theme number is out of range.
        :raises ConnectionError: If not connected to the device.
        :raises BleakError: If command transmission fails.
        """
        if not 1 <= theme <= 3:
            raise ValueError("Theme must be between 1 and 3")
        await self._send_command(
            cmd=CMD_CLOCK_SETTINGS,
            parameters=PARAMETERS_CLOCK_THEME,
            theme=theme,
        )

    async def set_clock_format(self, clock_format: ClockFormat) -> None:
        """Set the clock display format.

        The device acknowledges the command but does not report the format
        back, so callers should track the last value set.

        :param clock_format: 12-hour or 24-hour clock.
        :raises ConnectionError: If not connected to the device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(
            cmd=CMD_CLOCK_SETTINGS,
            parameters=PARAMETERS_CLOCK_FORMAT,
            clock_format=clock_format,
        )
