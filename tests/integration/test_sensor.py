"""Tests for the Besen sensor platform."""

from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    snapshot_platform,
)
from syrupy.assertion import SnapshotAssertion

from homeassistant.const import (
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    EntityCategory,
    Platform,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.besen_local._client.const import (
    CHARGING_STATUS,
    CHARGING_STATUS_DESCRIPTIONS,
    CURRENT_STATE,
    ERRORS,
    OUTPUT_STATE,
    PLUG_STATE,
)
from custom_components.besen_local._client.models import ChargeStatus
from custom_components.besen_local.sensor import (
    CHARGING_MESSAGES,
    CHARGING_STATES,
    CURRENT_STATES,
    ERROR_STATES,
    OUTPUT_STATES,
    PLUG_STATES,
)

from . import publish_besen_state
from .conftest import charger_state, setup_integration

POWER_ENTITY_ID = "sensor.garage_charging_power"
CHARGING_STATUS_ENTITY_ID = "sensor.garage_charging_status"
CHARGING_MESSAGE_ENTITY_ID = "sensor.garage_charging_message"
ACTIVE_CONNECTION_ENTITY_ID = "sensor.garage_active_connection"


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
@pytest.mark.parametrize("phases", [1, 3], ids=["single_phase", "three_phase"])
async def test_sensor_state(
    hass: HomeAssistant,
    snapshot: SnapshotAssertion,
    entity_registry: er.EntityRegistry,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
    phases: int,
) -> None:
    """Test sensor states and registry data."""

    mock_besen_client.state = charger_state(phases=phases)
    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    await snapshot_platform(hass, entity_registry, snapshot, mock_config_entry.entry_id)
    mock_besen_client.async_start.assert_awaited_once()


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_sensor_updates_from_client(
    hass: HomeAssistant,
    snapshot: SnapshotAssertion,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
) -> None:
    """Test sensor states update from client push data."""

    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    publish_besen_state(
        mock_besen_client,
        charger_state(
            charge=ChargeStatus(
                error_details="Emergency Stop",
                charging_status="Fault",
                charging_status_description="See Error State",
                plug_state="Disconnected",
                output_state="Idle",
                current_state="Ready to charge",
                power=7200,
                total_energy=123.45,
                session_energy=4.56,
                inner_temp_c=26.5,
            )
        ),
    )
    await hass.async_block_till_done()

    assert (state := hass.states.get(POWER_ENTITY_ID)) is not None
    assert state.state == "7200"
    assert (state := hass.states.get("sensor.garage_total_energy")) is not None
    assert state.state == "123.45"
    assert (state := hass.states.get("sensor.garage_session_energy")) is not None
    assert state.state == "4.56"
    assert (state := hass.states.get("sensor.garage_internal_temperature")) is not None
    assert state.state == "26.5"
    assert (state := hass.states.get(CHARGING_STATUS_ENTITY_ID)) is not None
    assert state.state == "fault"
    assert (state := hass.states.get(CHARGING_MESSAGE_ENTITY_ID)) is not None
    assert state.state == "see_error_state"
    assert (state := hass.states.get("sensor.garage_error_state")) is not None
    assert state.state == "emergency_stop"
    assert (state := hass.states.get("sensor.garage_plug_state")) is not None
    assert state.state == "disconnected"
    assert (state := hass.states.get("sensor.garage_output_state")) is not None
    assert state.state == "idle"
    assert (state := hass.states.get("sensor.garage_current_state")) is not None
    assert state.state == "ready_to_charge"

    publish_besen_state(
        mock_besen_client,
        charger_state(charge=ChargeStatus(charging_status="Scheduled")),
    )
    await hass.async_block_till_done()

    assert hass.states.get(CHARGING_STATUS_ENTITY_ID) == snapshot


async def test_sensor_unknown_value(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
) -> None:
    """Test a missing measurement is unknown while the charger is available."""

    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    publish_besen_state(mock_besen_client, charger_state(charge=ChargeStatus()))
    await hass.async_block_till_done()

    assert (state := hass.states.get(POWER_ENTITY_ID)) is not None
    assert state.state == STATE_UNKNOWN
    assert (state := hass.states.get(CHARGING_STATUS_ENTITY_ID)) is not None
    assert state.state == STATE_UNKNOWN
    assert (state := hass.states.get(CHARGING_MESSAGE_ENTITY_ID)) is not None
    assert state.state == STATE_UNKNOWN


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
@pytest.mark.parametrize(
    "value",
    [
        pytest.param(None, id="missing"),
        pytest.param("Unexpected", id="unsupported"),
        pytest.param("Unknown", id="unknown"),
        *(
            pytest.param(f"Unknown {index}", id=f"unknown_{index}")
            for index in range(11)
        ),
    ],
)
async def test_enum_sensors_unknown_for_unsupported_values(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
    value: str | None,
) -> None:
    """Test missing and undocumented protocol values clear the previous state."""

    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    publish_besen_state(
        mock_besen_client,
        charger_state(
            charge=ChargeStatus(
                error_details=value,
                charging_status=value,
                charging_status_description=value,
                plug_state=value,
                output_state=value,
                current_state=value,
            )
        ),
    )
    await hass.async_block_till_done()

    for entity_id in (
        CHARGING_STATUS_ENTITY_ID,
        CHARGING_MESSAGE_ENTITY_ID,
        "sensor.garage_error_state",
        "sensor.garage_plug_state",
        "sensor.garage_output_state",
        "sensor.garage_current_state",
    ):
        assert (state := hass.states.get(entity_id)) is not None
        assert state.state == STATE_UNKNOWN


@pytest.mark.parametrize(
    ("available", "authenticated"),
    [
        (False, True),
        (True, False),
    ],
)
async def test_sensor_unavailable_from_client_state(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
    available: bool,
    authenticated: bool,
) -> None:
    """Test sensor availability follows client connection and authentication."""

    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    publish_besen_state(
        mock_besen_client,
        charger_state(available=available, authenticated=authenticated),
    )
    await hass.async_block_till_done()

    assert (state := hass.states.get(POWER_ENTITY_ID)) is not None
    assert state.state == STATE_UNAVAILABLE
    assert (connection := hass.states.get(ACTIVE_CONNECTION_ENTITY_ID)) is not None
    assert connection.state == "disconnected"


async def test_diagnostic_sensor_defaults(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
) -> None:
    """Enable connection status by default and keep the existing sensor defaults."""

    mock_besen_client.state = charger_state(phases=3)
    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    entries = er.async_entries_for_config_entry(
        entity_registry, mock_config_entry.entry_id
    )
    diagnostic_entries = {
        entry.unique_id: entry
        for entry in entries
        if entry.entity_category is EntityCategory.DIAGNOSTIC
    }
    active = diagnostic_entries.pop(f"{mock_besen_client.address}_active_connection")
    assert active.disabled_by is None
    assert (state := hass.states.get(active.entity_id)) is not None
    assert state.state == "bluetooth"
    assert set(diagnostic_entries) == {
        f"{mock_besen_client.address}_external_temperature",
        f"{mock_besen_client.address}_error_state",
        f"{mock_besen_client.address}_current_state",
        f"{mock_besen_client.address}_l1_current",
        f"{mock_besen_client.address}_l1_voltage",
        f"{mock_besen_client.address}_l2_current",
        f"{mock_besen_client.address}_l2_voltage",
        f"{mock_besen_client.address}_l3_current",
        f"{mock_besen_client.address}_l3_voltage",
        f"{mock_besen_client.address}_output_state",
        f"{mock_besen_client.address}_plug_state",
    }
    for entry in diagnostic_entries.values():
        assert entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION
        assert hass.states.get(entry.entity_id) is None


@pytest.mark.parametrize(
    "entity_id",
    [
        "sensor.garage_session_current_limit",
        "sensor.garage_scheduled_start",
        "sensor.garage_charging_time_limit",
    ],
)
async def test_optional_session_sensors_disabled_by_default(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
    entity_id: str,
) -> None:
    """Test rarely used session sensors are disabled by default."""

    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    assert (entry := entity_registry.async_get(entity_id)) is not None
    assert entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert hass.states.get(entity_id) is None


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
@pytest.mark.parametrize(
    (
        "current_state",
        "scheduled_start",
        "charging_time_limit",
        "expected_start",
        "expected_limit",
    ),
    [
        pytest.param(
            "Charging Reservation",
            datetime(2026, 10, 1, 22, 0, tzinfo=UTC),
            30,
            "2026-10-01T22:00:00+00:00",
            "30",
            id="pending",
        ),
        pytest.param(
            "Charging",
            datetime(2026, 10, 1, 22, 0, tzinfo=UTC),
            30,
            "2026-10-01T22:00:00+00:00",
            "30",
            id="running",
        ),
        pytest.param(
            "Ready to charge", None, None, STATE_UNKNOWN, STATE_UNKNOWN, id="canceled"
        ),
        pytest.param(
            "Completed", None, None, STATE_UNKNOWN, STATE_UNKNOWN, id="completed"
        ),
    ],
)
async def test_schedule_sensors_follow_the_schedule(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
    current_state: str,
    scheduled_start: datetime | None,
    charging_time_limit: int | None,
    expected_start: str,
    expected_limit: str,
) -> None:
    """Test schedule sensors expose the library's normalized values."""

    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    publish_besen_state(
        mock_besen_client,
        charger_state(
            charge=ChargeStatus(
                current_state=current_state,
                scheduled_start=scheduled_start,
                charging_time_limit=charging_time_limit,
            )
        ),
    )
    await hass.async_block_till_done()

    assert (state := hass.states.get("sensor.garage_scheduled_start")) is not None
    assert state.state == expected_start
    assert (state := hass.states.get("sensor.garage_charging_time_limit")) is not None
    assert state.state == expected_limit


@pytest.mark.parametrize(("phases", "expected"), [(1, False), (3, True)])
async def test_three_phase_sensor_filtering(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    mock_config_entry: MockConfigEntry,
    mock_besen_client: Mock,
    phases: int,
    expected: bool,
) -> None:
    """Test L2 and L3 sensors are added only for three-phase chargers."""

    mock_besen_client.state = charger_state(phases=phases)
    await setup_integration(hass, mock_config_entry, [Platform.SENSOR])

    unique_ids = {
        entry.unique_id
        for entry in er.async_entries_for_config_entry(
            entity_registry, mock_config_entry.entry_id
        )
    }
    three_phase_unique_ids = {
        f"{mock_besen_client.address}_l2_voltage",
        f"{mock_besen_client.address}_l2_current",
        f"{mock_besen_client.address}_l3_voltage",
        f"{mock_besen_client.address}_l3_current",
    }
    assert three_phase_unique_ids.issubset(unique_ids) is expected


def test_enum_sensor_options_cover_known_library_states() -> None:
    """Test every known library state has a stable Home Assistant option."""

    assert set(ERROR_STATES) == set(ERRORS.values()) - {"Unknown"}
    assert set(CHARGING_STATES) == set(CHARGING_STATUS.values())
    assert set(CHARGING_MESSAGES) == set(CHARGING_STATUS_DESCRIPTIONS.values())
    assert set(PLUG_STATES) == set(PLUG_STATE) - {
        f"Unknown {index}" for index in range(6)
    }
    assert set(OUTPUT_STATES) == set(OUTPUT_STATE) - {
        f"Unknown {index}" for index in range(7)
    }
    assert set(CURRENT_STATES) == set(CURRENT_STATE) - {
        f"Unknown {index}" for index in range(11)
    }
