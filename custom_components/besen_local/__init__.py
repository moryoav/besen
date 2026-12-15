"""Besen Home Assistant integration."""

import logging

from bleak.backends.device import BLEDevice

from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothReachabilityIntent
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, CONF_HOST, CONF_NAME, CONF_PIN, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from ._client.client import BesenClient
from ._client.exceptions import CannotConnect, InvalidAuth
from ._client.udp import PROBE_PORT, BesenUdpClient
from .connection import BesenConnection
from .const import CONF_SERIAL, CONF_TRANSPORT, DOMAIN, PLATFORMS, TRANSPORT_LAN
from .coordinator import BesenCoordinator
from .lan import async_acquire_udp_hub
from .migration import async_migrate_legacy_entry
from .services import async_setup_services

type BesenConfigEntry = ConfigEntry[BesenCoordinator]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Besen integration."""

    async_setup_services(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BesenConfigEntry,
) -> bool:
    """Set up Besen from a config entry."""

    async_migrate_legacy_entry(hass, entry)

    address = entry.data[CONF_ADDRESS]
    pin = entry.data[CONF_PIN]
    clock_timezone = dt_util.get_default_time_zone()

    def _ble_device_provider() -> BLEDevice | None:
        return bluetooth.async_ble_device_from_address(
            hass,
            address,
            connectable=True,
        )

    def _create_bluetooth_client() -> BesenClient:
        return BesenClient(
            address=address,
            pin=pin,
            ble_device_provider=_ble_device_provider,
            logger=_LOGGER,
            advertised_name=entry.data[CONF_NAME],
            clock_timezone=clock_timezone,
        )

    use_lan = entry.data.get(CONF_TRANSPORT) == TRANSPORT_LAN
    if not use_lan and _ble_device_provider() is None:
        reason = bluetooth.async_address_reachability_diagnostics(
            hass,
            address,
            BluetoothReachabilityIntent.CONNECTION,
        )
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="no_connectable_path",
            translation_placeholders={"reason": reason},
        )

    client: BesenClient | BesenConnection
    if use_lan:
        has_bluetooth_address = not address.startswith("lan:")
        try:
            hub = await async_acquire_udp_hub(hass, allow_unbound=has_bluetooth_address)
        except CannotConnect as err:
            raise ConfigEntryNotReady(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
                translation_placeholders={"error": str(err)},
            ) from err
        client = BesenUdpClient(
            address=address,
            pin=pin,
            hub=hub,
            logger=_LOGGER,
            advertised_name=entry.data[CONF_NAME],
            host=entry.data[CONF_HOST],
            serial=entry.data[CONF_SERIAL],
            clock_timezone=clock_timezone,
        )
        client.port = entry.data.get(CONF_PORT, PROBE_PORT)
        if has_bluetooth_address:
            client = BesenConnection(
                client,
                bluetooth_factory=_create_bluetooth_client,
                bluetooth_reachable=lambda: _ble_device_provider() is not None,
                logger=_LOGGER,
            )
    else:
        client = _create_bluetooth_client()
    coordinator = BesenCoordinator(hass, entry, client, uses_lan=use_lan)

    try:
        await coordinator.async_start()
    except InvalidAuth as err:
        raise ConfigEntryAuthFailed from err
    except CannotConnect as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="cannot_connect",
            translation_placeholders={"error": str(err)},
        ) from err

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: BesenConfigEntry,
) -> bool:
    """Unload a Besen config entry."""

    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
