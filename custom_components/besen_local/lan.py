"""Share the LAN listener while entries or setup flows are using it."""

import asyncio
from dataclasses import dataclass, field
import logging
from typing import cast

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import Event, HomeAssistant, callback

from ._client.exceptions import CannotConnect
from ._client.udp import BesenUdpHub
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


@dataclass
class _UdpListener:
    hub: BesenUdpHub
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    users: int = 0


@callback
def _async_listener(hass: HomeAssistant) -> _UdpListener:
    key = f"{DOMAIN}_udp"
    if key not in hass.data:
        listener = _UdpListener(hub=BesenUdpHub())
        hass.data[key] = listener

        async def stop_listener(event: Event) -> None:
            await listener.hub.async_stop()

        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop_listener)
    return cast(_UdpListener, hass.data[key])


async def async_acquire_udp_hub(
    hass: HomeAssistant, *, allow_unbound: bool = False
) -> BesenUdpHub:
    """Acquire one use of the shared socket, including during setup."""
    listener = _async_listener(hass)
    async with listener.lock:
        try:
            await listener.hub.async_start()
        except CannotConnect as err:
            if not allow_unbound:
                raise
            _LOGGER.warning("Could not bind the Besen LAN listener: %s", err)
        listener.users += 1
    return listener.hub


async def async_release_udp_hub(hass: HomeAssistant) -> None:
    """Close the listener after its final entry or setup flow releases it."""
    listener = _async_listener(hass)
    async with listener.lock:
        listener.users -= 1
        if listener.users == 0:
            await listener.hub.async_stop()
