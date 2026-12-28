"""Constants for the Besen integration."""

from typing import Final

from homeassistant.const import Platform

DOMAIN: Final = "besen_local"
CONF_TRANSPORT: Final = "transport"
CONF_SERIAL: Final = "serial"
CONF_SHOW_SESSION_PARTICIPANTS: Final = "show_session_participants"
DEFAULT_SHOW_SESSION_PARTICIPANTS: Final = False
TRANSPORT_BLUETOOTH: Final = "bluetooth"
TRANSPORT_LAN: Final = "lan"
NAME: Final = "Besen"

PLATFORMS: Final = [Platform.NUMBER, Platform.SELECT, Platform.SENSOR, Platform.SWITCH]
