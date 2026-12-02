"""Prefer LAN and hand over to Bluetooth without overlapping sessions."""

import asyncio
from collections import deque
from collections.abc import Awaitable, Callable
from contextlib import suppress
from datetime import datetime
import logging
import socket
import time
from typing import Literal

from ._client.client import BesenClient
from ._client.exceptions import CannotConnect, CommandFailed, InvalidAuth
from ._client.models import BesenData, SessionRecord
from ._client.udp import BesenUdpClient

type Connection = Literal["wifi", "bluetooth", "disconnected"]

FAILOVER_DELAY = 10.0
MIN_BLUETOOTH_DWELL = 30.0
LAN_RETRY_INTERVAL = 120.0
MAX_RETRY_INTERVAL = 300.0
STATUS_TIMEOUT = 10.0


class BesenConnection:
    """Expose one stable client while selecting exactly one physical transport.

    The idle UDP listener can hear announcements during Bluetooth operation.
    A LAN trial always releases Bluetooth first. Failed trials restore Bluetooth
    and back off; commands are never moved or replayed across a handover.
    """

    def __init__(
        self,
        primary: BesenUdpClient,
        *,
        bluetooth_factory: Callable[[], BesenClient],
        bluetooth_reachable: Callable[[], bool],
        logger: logging.Logger,
    ) -> None:
        self.primary = primary
        self.address = primary.address
        self._expected_serial = primary.state.info.serial
        self._factory = bluetooth_factory
        self._reachable = bluetooth_reachable
        self._logger = logger
        self._state = primary.state
        self._session_records: deque[SessionRecord] = deque(maxlen=16)
        self._active_record: SessionRecord | None = None
        self._active: BesenClient | None = None
        self._kind: Connection = "disconnected"
        self._ready = False
        self._connecting = False
        self._stopping = True
        self._listeners: set[Callable[[BesenData], None]] = set()
        self._remove_listener: Callable[[], None] | None = None
        self._operation_lock = asyncio.Lock()
        self._commands_in_flight = 0
        self._commands_finished = asyncio.Event()
        self._commands_finished.set()
        self._start_lock = asyncio.Lock()
        self._stop_lock = asyncio.Lock()
        self._start_task: asyncio.Task[None] | None = None
        self._stop_generation = 0
        self._wake = asyncio.Event()
        self._runner: asyncio.Task[None] | None = None
        self._unhealthy_since: float | None = None
        self._lan_failed_at = 0.0
        self._next_lan_trial = 0.0
        self._forced_lan_trial = 0.0
        self._failures = 0

    @property
    def state(self) -> BesenData:
        """Return the active state, retaining unavailable cached values."""
        return self._state

    @property
    def is_connected(self) -> bool:
        """Return whether an owned transport still needs releasing."""
        return self._active is not None and self._active.is_connected

    @property
    def active_connection(self) -> Connection:
        """Report verified authentication, rather than the saved preference."""
        if self._ready and self._state.available and self._state.authenticated:
            return self._kind
        return "disconnected"

    def add_listener(self, listener: Callable[[BesenData], None]) -> Callable[[], None]:
        """Keep entity listeners attached across transport changes."""
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    def _publish(self, data: BesenData) -> None:
        self._state = data
        self._wake.set()
        for listener in tuple(self._listeners):
            listener(data)

    def _publish_active(self, data: BesenData) -> None:
        # Keep only ends observed on a verified transport. An existing record
        # in the returning client's snapshot belongs to its previous connection.
        if data.available and data.authenticated:
            record = data.last_session
            if record != self._active_record:
                self._active_record = record
                if record is not None and record not in self._session_records:
                    self._session_records.append(record)
        last_session = self._session_records[-1] if self._session_records else None
        if data.last_session != last_session:
            data = data.updated(last_session=last_session)
        self._publish(data)

    def _update(self, client: BesenClient, data: BesenData) -> None:
        if client is not self._active or self._connecting or self._stopping:
            return
        if self._kind == "wifi":
            if not (data.available and data.authenticated):
                self._ready = False
            if not self._ready:
                data = data.updated(available=False, authenticated=False)
        self._publish_active(data)

    async def async_start(self) -> None:
        """Try Wi-Fi first, using reachable Bluetooth if the network is down."""
        async with self._operation_lock:
            if self._runner is not None and not self._runner.done():
                return
            self._stopping = False
            try:
                await self._activate(self.primary, "wifi")
            except CannotConnect:
                if not self._reachable():
                    raise
                self._record_lan_failure()
                await self._activate(self._factory(), "bluetooth")
                self._set_retry_deadlines()
            self._runner = asyncio.create_task(self._run())

    async def async_stop(self) -> None:
        """Pause recovery as well as the active client, including reconfigure."""
        self._stopping = True
        if self._runner is not None:
            self._runner.cancel()
            with suppress(asyncio.CancelledError):
                await self._runner
            self._runner = None
        async with self._operation_lock:
            await self._release()

    async def _release(self) -> None:
        # Keep the existing session until its commands finish. The library can
        # send Stop while Start is waiting for an acknowledgement.
        while self._commands_in_flight:
            await self._commands_finished.wait()
        self._ready = False
        self._publish(self._state.updated(available=False, authenticated=False))
        if self._remove_listener is not None:
            self._remove_listener()
            self._remove_listener = None
        if self._active is not None:
            await self._active.async_stop()
            if self._active.is_connected:
                raise CannotConnect("Previous charger connection was not released")
            self._active = None
        self._kind = "disconnected"

    async def _activate(self, client: BesenClient, kind: Connection) -> None:
        await self._release()
        self._active = client
        self._active_record = client.state.last_session
        self._kind = kind
        self._connecting = True
        self._remove_listener = client.add_listener(
            lambda data: self._update(client, data)
        )
        try:
            await client.async_start()
            if kind == "wifi":
                await self.primary.async_wait_for_heartbeat()
            await client.async_wait_for_status(STATUS_TIMEOUT)
            if client.state.info.serial != self._expected_serial:
                raise CannotConnect("Live identity does not match the saved charger")
        except BaseException as err:
            await self._release()
            if isinstance(err, TimeoutError):
                raise CannotConnect("Charger did not confirm live status") from err
            raise
        finally:
            self._connecting = False
        self._ready = True
        self._unhealthy_since = None
        if kind == "wifi":
            self._failures = 0
        self._publish_active(client.state)
        self._logger.debug("Besen active connection: %s", kind)

    async def _async_verify_lan_reconnect(self, timeout: float) -> bool:
        """Require heartbeat and status from an automatic LAN relogin."""
        try:
            async with asyncio.timeout(max(timeout, 0)):
                await self.primary.async_wait_for_heartbeat()
                await self.primary.async_wait_for_status(STATUS_TIMEOUT)
                # Recheck both events without waiting through another relogin.
                async with asyncio.timeout(0):
                    await self.primary.async_wait_for_heartbeat()
        except CannotConnect, TimeoutError:
            return False
        self._ready = True
        self._unhealthy_since = None
        self._publish_active(self.primary.state)
        return True

    def _record_lan_failure(self) -> None:
        self._lan_failed_at = time.monotonic()
        self._failures += 1

    def _set_retry_deadlines(self) -> None:
        delay = min(
            MIN_BLUETOOTH_DWELL * 2 ** min(self._failures - 1, 4),
            MAX_RETRY_INTERVAL,
        )
        self._next_lan_trial = time.monotonic() + delay
        self._forced_lan_trial = time.monotonic() + max(delay, LAN_RETRY_INTERVAL)

    async def _try_lan_then_bluetooth(self) -> None:
        try:
            await self._activate(self.primary, "wifi")
            return
        except CannotConnect:
            self._record_lan_failure()
        if self._reachable():
            await self._activate(self._factory(), "bluetooth")
        self._set_retry_deadlines()

    async def _lan_announcement_matches(self, now: float) -> bool:
        """Use a fresh announcement only if LAN would connect to its address."""
        serial = self._expected_serial or ""
        last_seen = self.primary.hub.last_seen.get(serial, 0.0)
        if last_seen <= self._lan_failed_at or now - last_seen >= MIN_BLUETOOTH_DWELL:
            return False
        endpoint = self.primary.hub.discovered.get(serial)
        host = self.primary.host
        if endpoint is None or not host:
            return False
        if endpoint[0] == host:
            return True
        try:
            async with asyncio.timeout(2):
                addresses = await asyncio.get_running_loop().getaddrinfo(
                    host, None, family=socket.AF_INET, type=socket.SOCK_DGRAM
                )
        except OSError, TimeoutError:
            return False
        return bool(addresses) and addresses[0][4][0] == endpoint[0]

    async def _tick(self) -> None:
        now = time.monotonic()
        connection = self.active_connection
        if connection == "wifi":
            self._unhealthy_since = None
            return
        if self._active is not None and connection == "disconnected":
            if self._unhealthy_since is None:
                self._unhealthy_since = now
            deadline = self._unhealthy_since + FAILOVER_DELAY
            if self._kind == "wifi":
                state = self.primary.state
                if (
                    state.available
                    and state.authenticated
                    and await self._async_verify_lan_reconnect(deadline - now)
                ):
                    return
                if time.monotonic() < deadline:
                    return
                if self._reachable():
                    self._record_lan_failure()
                    await self._activate(self._factory(), "bluetooth")
                    self._set_retry_deadlines()
                return
            if now < deadline:
                return
            await self._try_lan_then_bluetooth()
            return
        if connection == "bluetooth":
            self._unhealthy_since = None
            if now < self._next_lan_trial or (
                now < self._forced_lan_trial
                and not await self._lan_announcement_matches(now)
            ):
                return
        elif now < self._next_lan_trial:
            return
        await self._try_lan_then_bluetooth()

    async def _run(self) -> None:
        while not self._stopping:
            self._wake.clear()
            with suppress(TimeoutError):
                async with asyncio.timeout(2):
                    await self._wake.wait()
            if self._stopping or self._state.auth_failed:
                return
            async with self._operation_lock:
                try:
                    await self._tick()
                except InvalidAuth:
                    self._publish(self._state.updated(auth_failed=True))
                    return
                except CannotConnect:
                    self._next_lan_trial = time.monotonic() + MIN_BLUETOOTH_DWELL
                    self._logger.debug("Besen handover could not verify a connection")
                except Exception as err:
                    self._next_lan_trial = time.monotonic() + MIN_BLUETOOTH_DWELL
                    self._logger.error("Besen recovery failed (%s)", type(err).__name__)

    async def _command(self, action: Callable[[BesenClient], Awaitable[None]]) -> None:
        client = self._active
        if client is None or self._stopping or self.active_connection == "disconnected":
            raise CommandFailed("Charger is not connected")
        self._commands_in_flight += 1
        self._commands_finished.clear()
        try:
            await action(client)
        finally:
            self._commands_in_flight -= 1
            if self._commands_in_flight == 0:
                self._commands_finished.set()

    async def async_start_charging(
        self, *, start: datetime | None = None, duration_minutes: int | None = None
    ) -> None:
        """Send once using the verified transport, without cross-transport replay."""
        generation = self._stop_generation

        async def send_start(client: BesenClient) -> None:
            async with self._start_lock:
                async with self._stop_lock:
                    if generation != self._stop_generation:
                        raise CommandFailed("Charge start was superseded by Stop")
                    if self.active_connection == "disconnected" or self._stopping:
                        raise CommandFailed("Charger is not connected")
                    task = asyncio.create_task(
                        client.async_start_charging(
                            start=start, duration_minutes=duration_minutes
                        )
                    )
                    self._start_task = task
                try:
                    await task
                except asyncio.CancelledError as err:
                    caller = asyncio.current_task()
                    assert caller is not None
                    if not caller.cancelling() and generation != self._stop_generation:
                        raise CommandFailed(
                            "Charge start was superseded by Stop"
                        ) from err
                    raise
                finally:
                    self._start_task = None

        await self._command(send_start)

    async def async_stop_charging(self) -> None:
        """Send stop through the current connection."""

        async def send_stop(client: BesenClient) -> None:
            self._stop_generation += 1
            async with self._stop_lock:
                task = self._start_task
                # besen registers this future under its write lock immediately
                # before sending Start. Cancelling after that point would close
                # the session, so let Stop use the same connection.
                if (
                    task is not None
                    and not task.done()
                    and client._charge_start_response is None
                ):
                    task.cancel()
                    await asyncio.gather(task, return_exceptions=True)
                await client.async_stop_charging()

        await self._command(send_stop)

    async def async_set_charge_amps(self, amps: int) -> None:
        """Set current through the current connection."""
        await self._command(lambda client: client.async_set_charge_amps(amps))

    async def async_set_temperature_unit(self, unit: str) -> None:
        """Set display units through the current connection."""
        await self._command(lambda client: client.async_set_temperature_unit(unit))
