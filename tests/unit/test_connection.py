"""Exercise transport ownership and command behavior without real hardware."""

import asyncio
from collections.abc import AsyncIterator
import logging
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest

from custom_components.besen_local._client.exceptions import (
    CannotConnect,
    CommandFailed,
    InvalidAuth,
)
from custom_components.besen_local._client.models import (
    BesenData,
    ChargerInfo,
    ChargeStatus,
    SessionRecord,
)
from custom_components.besen_local._client.udp import BesenUdpClient
from custom_components.besen_local.connection import BesenConnection

SERIAL = "8949281891483449"
HOST = "192.0.2.10"


def stub_client(kind: str, owners: set[str], calls: list[str]) -> Mock:
    """Record real ownership transitions, refusing overlapping connections."""
    client = Mock(spec=BesenUdpClient)
    client.address = "AA:BB"
    client.pin = "123456"
    client.host = HOST
    client._charge_start_response = None
    client.hub = SimpleNamespace(last_seen={}, discovered={})
    client.state = BesenData(info=ChargerInfo(address=client.address, serial=SERIAL))
    client.is_connected = False
    listeners = []

    def publish(data):
        client.state = data
        for listener in tuple(listeners):
            listener(data)

    def listen(callback):
        listeners.append(callback)
        return lambda: listeners.remove(callback)

    async def start():
        assert not owners, f"Overlapping connection: {owners} and {kind}"
        calls.append(f"start:{kind}")
        owners.add(kind)
        client.is_connected = True
        publish(
            client.state.updated(
                available=True,
                authenticated=True,
                auth_failed=False,
                charge=ChargeStatus(current_state="Not Connected"),
            )
        )

    async def stop():
        calls.append(f"stop:{kind}")
        owners.discard(kind)
        client.is_connected = False
        publish(client.state.updated(available=False, authenticated=False))

    client.publish = publish
    client.add_listener.side_effect = listen
    client.async_start = AsyncMock(side_effect=start)
    client.async_stop = AsyncMock(side_effect=stop)
    client.normal_stop = stop
    client.async_wait_for_heartbeat = AsyncMock()
    client.async_wait_for_status = AsyncMock()
    client.async_start_charging = AsyncMock()
    client.async_stop_charging = AsyncMock()
    client.async_set_charge_amps = AsyncMock()
    client.async_set_temperature_unit = AsyncMock()
    return client


@pytest.fixture
async def connection() -> AsyncIterator[SimpleNamespace]:
    owners = set()
    calls = []
    primary = stub_client("wifi", owners, calls)
    fallback = stub_client("bluetooth", owners, calls)
    reachable = Mock(return_value=True)
    factory = Mock(return_value=fallback)
    client = BesenConnection(
        primary,
        bluetooth_factory=factory,
        bluetooth_reachable=reachable,
        logger=logging.getLogger(__name__),
    )
    yield SimpleNamespace(
        client=client,
        primary=primary,
        fallback=fallback,
        reachable=reachable,
        factory=factory,
        owners=owners,
        calls=calls,
    )
    # A failed-cleanup test deliberately leaves the physical ownership set.
    primary.async_stop.side_effect = primary.normal_stop
    fallback.async_stop.side_effect = fallback.normal_stop
    await client.async_stop()
    assert not owners


async def failover(c):
    async with c.client._operation_lock:
        c.primary.publish(c.primary.state.updated(available=False, authenticated=False))
        c.client._unhealthy_since = time.monotonic() - 11
        await c.client._tick()


async def recover(c):
    async with c.client._operation_lock:
        c.client._next_lan_trial = 0
        c.primary.hub.discovered[SERIAL] = (HOST, 7248)
        c.primary.hub.last_seen[SERIAL] = time.monotonic()
        await c.client._tick()


async def test_wifi_start_and_idempotence(connection):
    c = connection
    await c.client.async_start()
    await c.client.async_start()
    assert c.client.active_connection == "wifi"
    assert c.client.address == "AA:BB" and c.client.is_connected
    c.factory.assert_not_called()
    c.primary.async_start.assert_awaited_once()
    await c.client.async_stop()
    assert c.client.active_connection == "disconnected"
    assert not c.client.is_connected and not c.owners


async def test_startup_outage_uses_bluetooth(connection):
    c = connection
    c.primary.async_start.side_effect = CannotConnect("network down")
    await c.client.async_start()
    assert c.client.active_connection == "bluetooth"
    assert c.owners == {"bluetooth"}
    c.primary.async_stop.assert_awaited()
    await c.client.async_set_charge_amps(16)
    await c.client.async_set_temperature_unit("Celsius")
    await c.client.async_stop_charging()
    c.fallback.async_set_charge_amps.assert_awaited_once_with(16)
    c.fallback.async_set_temperature_unit.assert_awaited_once_with("Celsius")
    c.fallback.async_stop_charging.assert_awaited_once()
    c.primary.async_stop_charging.assert_not_awaited()


async def test_outage_fallback_and_passive_recovery(connection):
    c = connection
    updates = []
    remove = c.client.add_listener(
        lambda data: updates.append(c.client.active_connection)
    )
    await c.client.async_start()
    stale_listener = c.primary.add_listener.call_args.args[0]
    await failover(c)
    assert c.client.active_connection == "bluetooth"
    stale_listener(c.primary.state.updated(auth_failed=True))
    assert not c.client.state.auth_failed
    await recover(c)
    assert c.client.active_connection == "wifi"
    assert c.owners == {"wifi"}
    assert "bluetooth" in updates and "disconnected" in updates
    assert c.calls.index("stop:wifi") < c.calls.index("start:bluetooth")
    assert c.calls.index("stop:bluetooth") < len(c.calls) - 1
    remove()


async def test_last_session_survives_fallback_and_lan_recovery(connection):
    c = connection
    first = SessionRecord(session_id="first", stop_reason_code=24)
    second = SessionRecord(session_id="second", stop_reason_code=13)
    third = SessionRecord(session_id="third", stop_reason_code=17)

    await c.client.async_start()
    assert c.client.state.last_session is None
    c.primary.publish(c.primary.state.updated(last_session=first))
    assert c.client.state.last_session == first

    await failover(c)
    assert c.client.active_connection == "bluetooth"
    assert c.client.state.last_session == first
    c.fallback.publish(c.fallback.state.updated(last_session=second))
    assert c.client.state.last_session == second

    await recover(c)
    assert c.client.active_connection == "wifi"
    assert c.client.state.last_session == second
    c.primary.publish(c.primary.state.updated(last_session=third))
    c.primary.publish(c.primary.state.updated(last_session=second))
    assert c.client.state.last_session == third


async def test_transient_outage_and_missing_bluetooth_path(connection):
    c = connection
    await c.client.async_start()
    c.primary.publish(c.primary.state.updated(available=False, authenticated=False))
    await c.client._tick()
    assert c.client.active_connection == "disconnected"
    c.factory.assert_not_called()
    c.reachable.return_value = False
    c.client._unhealthy_since = 0
    await c.client._tick()
    c.factory.assert_not_called()
    assert c.owners == {"wifi"}
    c.primary.publish(c.primary.state.updated(available=True, authenticated=True))
    await c.client._tick()
    assert c.client.active_connection == "wifi"


async def test_startup_without_any_path_raises(connection):
    c = connection
    c.primary.async_start.side_effect = CannotConnect("offline")
    c.reachable.return_value = False
    with pytest.raises(CannotConnect):
        await c.client.async_start()
    assert c.client.active_connection == "disconnected"
    c.factory.assert_not_called()


async def test_dwell_and_quiet_lan_periodic_recovery(connection):
    c = connection
    await c.client.async_start()
    await failover(c)
    c.primary.hub.last_seen[SERIAL] = time.monotonic()
    await c.client._tick()
    assert c.client.active_connection == "bluetooth"  # Minimum dwell.
    c.primary.hub.last_seen.clear()
    c.client._next_lan_trial = 0
    await c.client._tick()
    assert c.client.active_connection == "bluetooth"  # No recovery evidence.
    c.client._forced_lan_trial = 0
    await c.client._tick()
    assert c.client.active_connection == "wifi"  # Bounded periodic trial.


@pytest.mark.parametrize("configured_host", [HOST, "charger.example.test"])
async def test_fallback_waits_for_an_announcement_from_the_configured_address(
    connection, configured_host
):
    c = connection
    c.primary.host = configured_host
    await c.client.async_start()
    await failover(c)

    loop = asyncio.get_running_loop()
    addresses = await loop.getaddrinfo(HOST, None)
    with patch.object(loop, "getaddrinfo", return_value=addresses):
        async with c.client._operation_lock:
            c.client._next_lan_trial = 0
            c.primary.hub.discovered[SERIAL] = ("192.0.2.20", 7248)
            c.primary.hub.last_seen[SERIAL] = time.monotonic()
            await c.client._tick()
            assert c.client.active_connection == "bluetooth"
            c.fallback.async_stop.assert_not_awaited()

            c.primary.hub.discovered[SERIAL] = (HOST, 7248)
            c.primary.hub.last_seen[SERIAL] = time.monotonic()
            await c.client._tick()
    assert c.client.active_connection == "wifi"
    assert c.owners == {"wifi"}


async def test_failed_recovery_restores_bluetooth_and_backs_off(connection):
    c = connection
    await c.client.async_start()
    await failover(c)
    c.primary.async_wait_for_heartbeat.side_effect = TimeoutError
    await recover(c)
    assert c.client.active_connection == "bluetooth"
    assert c.client._next_lan_trial > time.monotonic()
    count = c.primary.async_start.await_count
    await c.client._tick()
    assert c.primary.async_start.await_count == count


@pytest.mark.parametrize("where", ["startup", "recovery"])
async def test_pin_rejection_never_falls_back(connection, where):
    c = connection
    if where == "recovery":
        await c.client.async_start()
        await failover(c)
    previous = c.factory.call_count
    c.primary.async_start.side_effect = InvalidAuth("bad PIN")
    with pytest.raises(InvalidAuth):
        if where == "startup":
            await c.client.async_start()
        else:
            await recover(c)
    assert c.client.active_connection == "disconnected"
    assert c.factory.call_count == previous


async def test_wrong_bluetooth_identity_is_rejected(connection):
    c = connection
    await c.client.async_start()
    c.fallback.state = c.fallback.state.updated(
        info=c.fallback.state.info.updated(serial="different")
    )
    with pytest.raises(CannotConnect, match="identity"):
        await failover(c)
    assert not c.owners
    with pytest.raises(CommandFailed, match="not connected"):
        await c.client.async_stop_charging()


async def test_fresh_status_required_before_activating(connection):
    c = connection
    c.primary.async_wait_for_status.side_effect = TimeoutError
    await c.client.async_start()
    assert c.client.active_connection == "bluetooth"


async def test_failed_release_prevents_second_transport(connection):
    c = connection
    await c.client.async_start()
    c.primary.async_stop.side_effect = None  # Physical connection remains owned.
    with pytest.raises(CannotConnect, match="not released"):
        await failover(c)
    assert c.owners == {"wifi"}
    c.fallback.async_start.assert_not_awaited()


async def test_handover_waits_for_command_and_never_replays(connection):
    c = connection
    await c.client.async_start()
    sent = asyncio.Event()
    finish = asyncio.Event()

    async def uncertain_start(**kwargs):
        c.primary._charge_start_response = asyncio.get_running_loop().create_future()
        sent.set()
        await finish.wait()
        raise CommandFailed("Acknowledgement lost")

    c.primary.async_start_charging.side_effect = uncertain_start
    command = asyncio.create_task(c.client.async_start_charging())
    await sent.wait()
    async with asyncio.timeout(1):
        await c.client.async_stop_charging()
    c.primary.async_stop_charging.assert_awaited_once()
    assert not command.done()
    handover = asyncio.create_task(failover(c))
    await asyncio.sleep(0)
    assert c.owners == {"wifi"}
    with pytest.raises(CommandFailed, match="not connected"):
        await c.client.async_set_charge_amps(10)
    finish.set()
    with pytest.raises(CommandFailed, match="Acknowledgement"):
        await command
    await handover
    c.fallback.async_start_charging.assert_not_awaited()
    c.fallback.async_stop_charging.assert_not_awaited()
    c.fallback.async_set_charge_amps.assert_not_awaited()
    assert c.client.active_connection == "bluetooth"


async def test_stop_cancels_unsent_and_queued_starts(connection):
    c = connection
    await c.client.async_start()
    preparing = asyncio.Event()
    current_available = asyncio.Event()
    sent = Mock()

    async def prepare_start(**kwargs):
        preparing.set()
        await current_available.wait()
        sent()

    c.primary.async_start_charging.side_effect = prepare_start
    first = asyncio.create_task(c.client.async_start_charging())
    await preparing.wait()
    queued = asyncio.create_task(c.client.async_start_charging())
    await asyncio.sleep(0)
    async with asyncio.timeout(1):
        await c.client.async_stop_charging()
    c.primary.async_stop_charging.assert_awaited_once()
    current_available.set()
    for command in (first, queued):
        with pytest.raises(CommandFailed, match="superseded"):
            await command
    sent.assert_not_called()
    c.primary.async_start_charging.assert_awaited_once()
    await c.client.async_start_charging()
    sent.assert_called_once()


@pytest.mark.parametrize("fresh_status", [False, True])
async def test_lan_relogin_needs_fresh_status_before_restoring_availability(
    connection, fresh_status
):
    c = connection
    await c.client.async_start()

    async def wait_for_status(_timeout):
        if not fresh_status:
            await asyncio.Event().wait()

    c.primary.async_wait_for_status.side_effect = wait_for_status
    async with c.client._operation_lock:
        c.primary.publish(c.primary.state.updated(available=False, authenticated=False))
        c.client._unhealthy_since = time.monotonic() - 11
        c.primary.publish(c.primary.state.updated(available=True, authenticated=True))
        assert c.client.active_connection == "disconnected"
        assert not c.client.state.available
        await c.client._tick()
    assert c.client.active_connection == ("wifi" if fresh_status else "bluetooth")


async def test_bluetooth_outage_tries_lan(connection):
    c = connection
    await c.client.async_start()
    await failover(c)
    c.fallback.publish(c.fallback.state.updated(available=False, authenticated=False))
    c.client._unhealthy_since = time.monotonic() - 11
    await c.client._tick()
    assert c.client.active_connection == "wifi"


async def test_both_connections_lost_then_recovery(connection):
    c = connection
    await c.client.async_start()
    await failover(c)
    normal_start = c.primary.async_start.side_effect
    c.primary.async_start.side_effect = CannotConnect("offline")
    c.reachable.return_value = False
    c.client._forced_lan_trial = c.client._next_lan_trial = 0
    await c.client._tick()
    assert c.client.active_connection == "disconnected"
    await c.client._tick()  # Backoff while neither connection exists.
    c.primary.async_start.side_effect = normal_start
    c.reachable.return_value = True
    c.client._next_lan_trial = 0
    await c.client._tick()
    assert c.client.active_connection == "wifi"


async def test_cancelled_trial_releases_socket_owner(connection):
    c = connection
    c.primary.async_wait_for_heartbeat.side_effect = asyncio.CancelledError
    with pytest.raises(asyncio.CancelledError):
        await c.client.async_start()
    assert not c.owners and not c.client.is_connected


async def test_recovery_runner_handles_offline_and_auth_failure(connection):
    c = connection
    await c.client.async_start()
    await asyncio.sleep(0)
    with patch.object(c.client, "_tick", new=AsyncMock(side_effect=CannotConnect)):
        c.client._wake.set()
        await asyncio.sleep(0)
        await asyncio.sleep(0)
    c.primary.publish(c.primary.state.updated(auth_failed=True, authenticated=False))
    await c.client._runner
    assert c.client.active_connection == "disconnected"
