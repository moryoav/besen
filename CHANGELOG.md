# Changelog

All notable changes to this project will be documented in this file.

This project follows semantic versioning where practical. Tags use a `v` prefix, for example `v0.1.0`.

The `besen` Python library was developed in this repository until 0.4.8. Its entries remain below, and later library releases are listed in the [py-besen changelog](https://github.com/moryoav/py-besen/blob/main/CHANGELOG.md).

## [Unreleased]

## [1.3.0] - 2026-12-28 (Besen Local)

### Added

- Restored `started_by` and `stopped_by` through **Show session starter and stopper**, a per-charger setting that starts off for new setups and upgraded entries without a saved preference. Enable it during setup, in **Configure**, or in **Reconfigure** > **Session starter and stopper**. [PR #29](https://github.com/moryoav/besen/pull/29)

### Privacy

- Documented that enabling the setting can expose phone or RFID card identifiers to Home Assistant users who can read the sensors. Recorder can save those values. Turning the setting off hides the attributes again, and previously saved values follow Recorder retention settings. [Session sensor guide](https://github.com/moryoav/besen/blob/v1.3.0/docs/session-sensors.md#session-starter-and-stopper)

### Changed

- Updated installation instructions to use the default Home Assistant Marketplace catalog. [Catalog addition](https://github.com/hacs/default/pull/15450)

## [1.2.3] - 2026-12-18 (Besen Local)

### Fixed

- Fixed the **Start charging** action target so the Home Assistant action editor offers the Besen Local **Charge** switch. [PR #27](https://github.com/moryoav/besen/pull/27)

### Privacy

- Removed `started_by` and `stopped_by` from session sensor attributes to keep phone and RFID card identifiers out of entity state and new Recorder entries. Update any automations or templates that read those attributes. [PR #28](https://github.com/moryoav/besen/pull/28)
- Documented how Home Assistant retains previously recorded entries. [Session sensor guide](https://github.com/moryoav/besen/blob/v1.2.3/docs/session-sensors.md#upgrading-from-earlier-releases)

## [1.2.2] - 2026-12-15 (Besen Local)

### Fixed

- Fixed charger clock sync outside UTC+8 so schedules set in the charger app follow local time. Bluetooth and LAN now use the time zone configured in Home Assistant. [Clock sync report](https://github.com/moryoav/py-besen/issues/20)

### Changed

- Bundled the [py-besen 0.9.0 charger client](https://github.com/moryoav/py-besen/releases/tag/v0.9.0) with fixes for scheduled starts and timestamp readback around daylight saving changes.

### Validation

- Verified the Home Assistant time zone on simulated Bluetooth and LAN connections. Physical charger validation is pending.

## [1.2.1] - 2026-12-02 (Besen Local)

### Changed

- Put Marketplace search first in the installation guide and kept the direct repository link for custom installs.
- Documented the shared EVSEMaster LAN port and how to use Besen Local over Bluetooth for another charger on the same Home Assistant host.

## [1.2.0] - 2026-12-02 (Besen Local)

### Changed

- Bundled the [py-besen 0.8.0 charger client](https://github.com/moryoav/py-besen/releases/tag/v0.8.0) with fixes for scheduled charging, Bluetooth notification handling, and LAN reconnects.
- Confirmed the LAN address before verifying the charger after Bluetooth Wi-Fi setup. Use a DHCP reservation or hostname to keep the configured endpoint stable.
- Offered a way to finish verified Bluetooth setup when the LAN address is unavailable.

### Fixed

- Kept the Bluetooth fallback active when an announcement comes from a different LAN address than the one configured.

## [1.1.0] - 2026-12-02 (Besen Local)

### Added

- Added a Last session stop reason sensor with the reported starter, stopper, session ID, raw reason code and start and end times. Retained the last observed stop reason through automatic Bluetooth fallback and LAN recovery.
- Added the reported session ID and starter as attributes of Session start.

### Changed

- Bundled the `besen` 0.7.0 charger client in `besen_local.zip` so the integration uses its own copy.

### Validation

- Covered session reports, duplicate records, transport handovers and diagnostic redaction with automated tests. Physical charging-session validation remains pending.

## [1.0.1] - 2026-12-02 (Besen Local)

### Changed

- Published `besen_local.zip` with each release so Marketplace installs and updates download the release asset.

### Fixed

- Excluded private session identifiers from diagnostic downloads with newer versions of the `besen` library.

## [1.0.0] - 2026-12-02 (Besen Local)

### Changed

- Renamed the custom integration to Besen Local and changed its Home Assistant domain to `besen_local`.
- Required Home Assistant 2026.11.0 or later and `besen` 0.6.1 or later.
- Added the EV charging category and switched to standard Hassfest validation.

### Upgrading

Follow the [Besen Local migration guide](https://github.com/moryoav/besen/blob/main/docs/migration.md) to replace the previous custom package and set up the charger under the new domain.

## [0.7.1] - 2026-12-02 (custom integration)

### Added

- Added automatic Bluetooth fallback for LAN entries with a saved Bluetooth address. Return to LAN when communication recovers and keep one active session per charger.
- Added an Active connection diagnostic sensor that reports Wi-Fi, Bluetooth, or Disconnected.

## [0.7.0] - 2026-12-02 (custom integration)

### Added

- Added Wi-Fi provisioning during Bluetooth setup and through Reconfigure. Verify live LAN status and identity before saving the connection choice. Keep network credentials out of the entry.

## [0.6.2] - 2026-11-05 (HACS integration)

### Fixed

- Fixed startup on Home Assistant 2026.11 by importing `StateType` from `homeassistant.helpers.typing`. The previous import prevented the integration from loading and left Besen entities unavailable.

### Updating

Update through HACS and restart Home Assistant. Keep the existing Besen entry and connection settings.

### Validation

- Passed 235 tests and 93 snapshots on Home Assistant 2026.9.2, plus Ruff, mypy, compilation and Core alignment. Verified that the fixed sensor platform imports successfully on Home Assistant 2026.11.0, where the previous import fails.
- Physical charger startup validation remains pending.

## [0.6.1] - 2026-10-22 (HACS integration)

### Fixed

- Prevented overlapping Reconfigure, PIN recovery and entry reloads from opening competing connections or restarting a retired connection.
- Retained unfinished connection cleanup and retried it before another connection starts. Preserved the previous settings after failed or cancelled validation and deferred recovery until open connection forms finish.
- Verified saved or registered charger identity during Bluetooth recovery and startup. Rejected duplicate charger serials before saving or loading an entry, and saved the serial learned from legacy Bluetooth entries.
- Cleared provisional identity when initial LAN setup retries another address and clarified identity errors for either connection type.

### Updating

Update through HACS and restart Home Assistant. Keep the existing Besen entry and connection settings.

### Validation

- Passed 235 tests and 93 snapshots on Home Assistant 2026.9.2, with 100% line coverage and 99.42% combined line and branch coverage. Passed the integration suite on Home Assistant 2026.10.2, Ruff, mypy, Core alignment and Hassfest with package validation.
- Matched the production backport to reviewed Core commit `70818ac86811`, while preserving HACS migration support and regression coverage.

## [0.6.0] - 2026-10-19 (HACS integration)

### Added

- Add LAN setup with the charger's IP address or hostname and 6-digit PIN, using the published `besen` 0.6.1 library and the existing entities and controls.
- Add Reconfigure choices for LAN and Bluetooth, verifying the new connection before saving and preserving existing entity IDs and history. Restore the previous connection after failed or cancelled validation.
- Share one UDP listener between LAN chargers and setup flows, route by serial and close the listener after its final user unloads. Reject duplicate charger identities and redact LAN addresses in diagnostics.

### Updating

Update through HACS and restart Home Assistant. Keep the existing Besen entry. To use LAN, the charger must already be connected to Wi-Fi; select **Reconfigure** > **Use LAN** and enter its address and PIN. Allow inbound UDP 28376 to Home Assistant and outbound UDP to the charger, normally 7248. See [LAN setup](docs/lan.md).

Only the selected transport is active. Bluetooth fallback and Wi-Fi credential provisioning are not included in this release.

### Validation

- Pass 173 tests and 93 snapshots with 98.76% integration coverage against Home Assistant 2026.9.2 and the published `besen` 0.6.1 package, plus Ruff, mypy and Core alignment. Cover transport cancellation, failed verification, shared listener cleanup, serial checks and preservation of entity and device IDs.

## [0.5.15] - 2026-10-18 (HACS integration)

### Changed

- Require `besen` 0.6.1 or later as the library foundation for local Wi-Fi and UDP support. Keep the current HACS Bluetooth setup, entities and controls.
- Validate the complete Besen custom override with the official Hassfest image, including package checks. Model only its exclusive `besen` dependency separately from the replaced built-in integration and normalize the minimum requirement for the official dependency checker; retain all validation rules, other Core requirements and package constraints, with regression coverage for shared dependencies and context restoration.

### Validation

- Pass 143 tests and 93 snapshots with 99.80% integration coverage against Home Assistant 2026.9.2, plus Ruff, mypy and Core alignment.

## [0.5.14] - 2026-10-17 (HACS integration)

### Changed

- Require `besen` 0.5.0 or later and read the corrected `Scheduled` charging status directly from the library. Remove the old `Cancel` mapping. The sensor continues to report `scheduled` for a pending scheduled start.

### Updating

Update through HACS and restart Home Assistant to install the integration and library together. Keep the existing Besen entry and automations that use `scheduled`. Older HACS releases expect the previous library label and should be upgraded together with the library.

### Validation

- Passed 131 tests and 93 snapshots with 99.80% integration coverage against Home Assistant 2026.9.2 and `besen` 0.5.0, plus Ruff, mypy, compilation, and Core alignment.
- Verified eight synthetic packet-to-sensor flows, including scheduling, charging, cancellation, completion, fault recovery, and stale reports. No physical charger was operated.
- Known CI limitation: the published Hassfest image still checks against `besen==0.4.7`. The integration requires `besen>=0.5.0`, paired with the Core adoption in [PR #186968](https://github.com/home-assistant/core/pull/186968). The validator remains enabled.

## [0.5.13] - 2026-10-17 (HACS integration)

### Changed

- Require `besen` 0.4.11 or later for schedule state handling, including inactive values and stale session reports.
- Read **Scheduled start** and **Charging time limit** directly from the library and remove the integration's separate schedule filter, matching [Home Assistant Core #186783](https://github.com/home-assistant/core/pull/186783).

### Updating

Update through HACS and restart Home Assistant. The library is upgraded if needed. Keep the existing Besen entry and automations.

### Validation

- Passed 131 tests and 92 snapshots with 99.80% integration coverage against Home Assistant 2026.9.2 and the published `besen` 0.4.11 package, plus Ruff, mypy, compilation, and Core alignment.
- Verified synthetic packet-to-sensor flows in both report orders, including cancellation, completion, fault recovery, late reports, and a new schedule. No physical charger was operated.
- Known CI limitation: the published Hassfest image still checks against `besen==0.4.7`, while the integration requires `besen>=0.4.11`. This is the same release-image mismatch affecting 0.5.12. The validator remains enabled.

## [0.5.12] - 2026-10-16 (HACS integration)

### Fixed

- Reject durations containing seconds instead of silently shortening them to whole minutes. The **Start charging** duration selector now accepts whole minutes only.

### Changed

- Align the action code and tests with the implementation merged in [Home Assistant Core #184113](https://github.com/home-assistant/core/pull/184113), including string enums for the action name and fields.
- Explain that a pending scheduled start is cancelled with the `switch.turn_off` action on the **Charge** switch. The switch is already off while a start is scheduled, so its dashboard toggle cannot cancel it.

### Updating

Update through HACS and restart Home Assistant. Keep the existing Besen entry. If an automation supplies seconds in `duration`, change it to a whole number of minutes. The library requirement remains `besen>=0.4.10`.

### Validation

- Passed 131 tests and 92 snapshots with 99.80% integration coverage against Home Assistant 2026.9.2 and the published `besen` 0.4.10 package, plus Ruff, mypy, and Core alignment.
- Known CI limitation: the published Hassfest image still checks against `besen==0.4.7`, while the integration requires `besen>=0.4.10`. The same failure affects 0.5.11. This dependency check is expected to pass once the official image includes Core's newer library version.

## [0.5.11] - 2026-10-01 (HACS integration)

### Fixed

- A start no longer falls back to the charger's maximum current when the charger has not reported its charging current. The **Charge** switch and the **Start charging** action now fail with an error in that case, and the library keeps asking the charger for the value. A start also stores its current on the charger, so the old fallback could raise the **Charging current** setting to the maximum.
- The **Current state** sensor was one state ahead, for example **Ready to charge** with nothing plugged in and **Completed** while charging. It now matches the charger and shows **Charging reservation** while a start is scheduled.
- The **Charge** switch and the **Start charging** action work again after a session has finished. The charger refuses an immediate start in that state until it receives a stop, which the library now sends first.

### Changed

- Rename the **Charging status** state `canceled` to `scheduled`, shown as **Scheduled**. The charger reports it while a scheduled start is pending. Automations that use `canceled` need the new value.
- Show **Scheduled start** and **Charging time limit** only while a schedule is pending or a session is running. The charger keeps reporting them after a schedule is cancelled or a session has finished.
- Require `besen` 0.4.10 or later for the fixes above.

### Updating

Install the update through HACS and restart Home Assistant, which installs `besen` 0.4.10. Keep the existing Besen entry. If an automation uses the **Charging status** state `canceled`, change it to `scheduled`.

### Validation

- Passed 130 tests and 92 snapshots with 99.80% coverage of the integration, against the published `besen` 0.4.10 package from PyPI, plus Ruff, mypy, Core alignment, and HACS validation.

## [0.5.10] - 2026-10-01 (HACS integration)

### Added

- Add the **Start charging** action (`besen.start_charging`) for scheduled and time-limited charging. It targets the **Charge** switch and takes an optional `start`, at most 24 hours ahead, and an optional `duration`. The **Scheduled start** and **Charging time limit** sensors show the schedule the charger accepted. See [scheduled charging](https://github.com/moryoav/besen/blob/main/docs/scheduled-charging.md).

### Changed

- Require `besen` 0.4.9 or later for scheduled and time-limited starts. The **Charge** switch, the other entities, and existing automations are unchanged.
- Keep the accepted Core checksums and record the files that carry the action as development overrides and additions until a Core PR adopts it.
- Move the `besen` Python library, with its history, to [moryoav/py-besen](https://github.com/moryoav/py-besen). This repository now contains only the HACS integration, which installs the library from PyPI as before. Existing installations, entities, and settings are unchanged.
- Run the integration tests against the library version required by the manifest, installed from PyPI, instead of the source in this repository.

### Updating

Install the update through HACS and restart Home Assistant, which installs `besen` 0.4.9. Keep the existing Besen entry. The new action is available as **Besen: Start charging** in automations, scripts, and **Developer tools** > **Actions**.

### Validation

- Passed 126 tests and 92 snapshots with 99.80% coverage of the integration, against the published `besen` 0.4.9 package from PyPI, plus Ruff, mypy, Core alignment, and HACS validation.

## [0.5.9] - 2026-09-30 (HACS integration)

### Added

- Add **Session start** and **Session duration** sensors for the current or most recently completed charging session, enabled by default.
- Add **Session current limit**, **Scheduled start**, and **Charging time limit** sensors, disabled by default. Enable them from the charger's device page. Sessions started from Home Assistant are immediate and set no time limit, so their Scheduled start is the time of the start request and Charging time limit stays unknown; both are set when a start is scheduled or limited elsewhere, such as in the vendor app.

### Changed

- Bump the dependency to `besen==0.4.8` for the session fields. Diagnostics downloads include the new session values. Existing entities, settings, and charging behavior are unchanged.
- Match Core's Platinum quality tier and its `repair-issues` exemption in the manifest and quality scale checklist.
- Keep the accepted Core checksums and record `sensor.py` and the extended `strings.json` as development overrides until a Core PR adopts the session sensors.

### Updating

Install the update through HACS and restart Home Assistant, which installs `besen` 0.4.8. Keep the existing Besen entry; the new sensors appear on the charger's device page.

### Validation

- Passed 276 tests and 92 snapshots with 96.98% combined coverage, plus Ruff, mypy, Core alignment, hassfest, and package validation.
- Passed the 104 integration tests and 92 snapshots against the published `besen` 0.4.8 package from PyPI. No physical charger was operated for this change.

## [0.4.8] - 2026-09-30 (Python library)

### Added

- Decode the session start, elapsed session time, session current limit, scheduled start, and charging time limit from the live and completed session reports. They are exposed as the `ChargeStatus` fields `session_start`, `session_duration` (seconds), `session_current_limit` (amperes), `scheduled_start`, and `charging_time_limit` (minutes). The firmware calls a scheduled start a reservation.
- Timestamps are timezone-aware UTC datetimes, decoded in the same Unix epoch format the library writes when it syncs the charger clock and requests charging. Unset timestamps and limits and an unlimited time limit are `None`, while a zero duration stays `0`.

### Changed

- The new fields default to `None` until the first session report, and a later report without them clears previous values. Session energy decoding, charging commands, clock synchronization, and the existing public API are unchanged.

### Validation

- Cover both report types, extended and truncated payloads, sentinel values, clearing previous values, and a round trip of a timestamp written by the library.
- Passed 276 tests and 92 snapshots with 96.98% combined coverage, plus Ruff, mypy, Core alignment, and package validation. No physical charger was operated for this change.

## [0.5.8] - 2026-09-30 (HACS integration)

### Changed

- Remove **Reconfigure** from the charger entry menu to match Home Assistant Core, which marks the `reconfiguration-flow` quality rule exempt for Besen. The Bluetooth address is the unique ID, and a changed PIN is handled by the reauthentication prompt.
- Keep the non-ASCII PIN check from 0.5.7 and the Python library at `besen==0.4.7`. Entities, settings, and charging behavior are unchanged.

### Updating

Install the update through HACS and restart Home Assistant. Keep the existing Besen entry. After changing the PIN on the charger, reload the Besen entry and enter the new PIN when Home Assistant asks you to reauthenticate.

### Validation

- Passed 241 tests and 72 snapshots with 96.95% combined coverage, plus Ruff, mypy, Core alignment, hassfest, and package validation.

## [0.5.7] - 2026-09-29 (HACS integration)

### Added

- Restore **Reconfigure** in the charger entry menu to update the saved PIN without removing the integration. The new PIN is checked with the same charger before the existing entry is updated and reloaded, keeping its entities, history, names, and options. Only the PIN saved in Home Assistant changes, not the PIN on the charger.

### Changed

- The charger accepts one Bluetooth connection, so submitting the form briefly closes it for the check. If the check fails, the saved PIN is kept and the integration reconnects with it. No charging commands are sent.
- Mark the `reconfiguration-flow` quality scale rule done. Keep the Python library at `besen==0.4.7`.

### Fixed

- Reject PINs that contain non-ASCII digits, such as Arabic-Indic or full-width digits, as invalid authentication before connecting to the charger.

### Updating

Install the update through HACS and restart Home Assistant. Keep the existing Besen entry. To change the saved PIN, open **Settings** > **Devices & services** > **Besen**, open the charger entry menu, and select **Reconfigure**.

### Validation

- Passed 249 tests and 72 snapshots with 97.00% combined coverage, plus Ruff, mypy, Core alignment, hassfest, and package validation. Testing on a physical charger is pending.

## [0.5.6] - 2026-09-29 (HACS integration)

### Changed

- Use named constants for the serial number and device name redaction keys in diagnostics.
- Snapshot the complete diagnostics download in tests while retaining explicit checks for private data, cached-state preservation, and no charger commands.

### Validation

- Passed 239 tests and 67 snapshots with 96.95% combined coverage, plus Ruff, mypy, Core alignment, and package validation. Physical Home Assistant testing is pending.

## [0.5.5] - 2026-09-29 (HACS integration)

### Added

- Add **Download diagnostics** to help troubleshoot charger issues. The download includes charger details, settings, readings, and connection/authentication status.
- Redact the PIN, Bluetooth address, serial number, and charger names. Raw command replies and free-text errors are excluded.
- Read cached data only, without sending commands or interrupting charging. If setup has not completed, return the redacted configuration.

### Changed

- Mark the integration as Silver and the diagnostics quality rule as done.
- Keep the Python library at `besen==0.4.7`. Charging controls and Bluetooth connection behavior are unchanged.

### Updating

Install the update through HACS and restart Home Assistant. Keep the existing Besen entry. Open **Settings** > **Devices & services** > **Besen**, then open the charger entry menu and select **Download diagnostics**.

### Testing

Automated tests cover the download, redaction, connection and authentication states, missing readings, and preservation of cached data. Testing on a physical charger is still pending.

## [0.5.4] - 2026-09-18 (HACS integration)

### Added

- Restore PIN reauthentication. When the charger rejects the saved PIN during setup or reconnection, Home Assistant opens a reauthentication prompt for the existing entry. The new PIN is validated with the same charger before the entry is updated and reloaded, keeping its entities, history, names, and options. An invalid PIN keeps the form open, and a connection error leaves the saved PIN unchanged.

### Changed

- Bump the dependency to `besen==0.4.7` for its typed PIN rejection state. Automatic reconnect attempts pause after a rejected PIN, and Bluetooth outages or incomplete logins never ask for a PIN.
- Mark the `reauthentication-flow` and `action-exceptions` quality scale rules done. The manifest tier remains Bronze until Core accepts Silver.
- Keep the accepted Core checksums and record the four changed integration files as explained development overrides until a Core PR adopts them. Existing entities, settings, charging commands, and automation behavior are unchanged.

### Validation

- Passed 227 tests and 66 snapshots with 96.92% combined coverage, plus Ruff, mypy, Core alignment, and package validation.
- Passed the 93 integration tests and 66 snapshots against the published `besen` 0.4.7 package from PyPI. No physical charger was operated for this change.

## [0.4.7] - 2026-09-18 (Python library)

### Added

- Add the typed `BesenData.auth_failed` state for an explicit PIN rejection. A Bluetooth outage, an incomplete login, or error-message text cannot be mistaken for rejected credentials.

### Changed

- Stop watchdog and reconnect retries after the charger rejects the PIN, and ignore queued packets from the rejected login. A new login attempt clears the failure state.
- Charging commands, response correlation, outage logging, and the existing public API are unchanged.

### Validation

- Cover explicit and unsolicited rejections, rejected-login packet ordering, watchdog and reconnect suppression, recovery with a replacement PIN, and startup rejection.
- Passed 227 tests and 66 snapshots with 96.92% combined coverage, plus Ruff, mypy, Core alignment, and package validation. No physical charger was operated for this change.

## [0.5.3] - 2026-09-17 (HACS integration)

### Changed

- Bump the dependency to `besen==0.4.6`. Home Assistant now logs one message when the charger becomes unavailable, including the reason, and one when Bluetooth and authentication are both restored, instead of a warning every ten minutes.
- Report a PIN rejected while reconnecting with one warning per outage. Routine reconnect details are available with debug logging.
- Preserve the accepted Core integration baseline and existing entities, settings, charging commands, and automation behavior.

### Validation

- Passed 196 tests and 66 snapshots with 96.39% combined coverage, plus Ruff, mypy, Core alignment, and package validation.
- Verified the published `besen` 0.4.6 package on PyPI. No physical charger was operated for this logging-only change.

## [0.4.6] - 2026-09-17 (Python library)

### Changed

- Log one `INFO` message when a previously usable charger becomes unavailable, including the device name and reason, and one `INFO` message when it is available again. This replaces the warning repeated every ten minutes and addresses Home Assistant's `log-when-unavailable` quality rule.
- Report recovery only after Bluetooth availability and authentication are both restored. Initial setup, intentional shutdown, and restart do not log outage or recovery messages.
- Report a PIN rejected while reconnecting with one `WARNING` per outage instead of an error on every watchdog cycle. The charger stays unavailable until the PIN is corrected.
- Move routine watchdog, login-retry, and connection-release details to `DEBUG`, and remove the duplicate reconnect success message. Unexpected packet-handling failures remain warnings.
- Charging commands, response correlation, retry behavior, timing, and public APIs are unchanged.

### Validation

- Cover each availability and authentication loss combination, long watchdog outages, duplicate disconnect callbacks, silent reconnect retries, rejected PINs across two outages, shutdown during an outage, and initial setup failures.
- Passed 196 tests and 66 snapshots with 96.39% combined coverage, plus Ruff, mypy, Core alignment, and package validation. No physical charger was operated for this logging-only change.

## [0.5.2] - 2026-09-14 (HACS integration)

### Fixed

- Bump the dependency to `besen==0.4.5` to correct charge-start response matching for both single-phase and three-phase chargers, including three-phase units that report connector 1.
- Preserve the accepted Core integration baseline and existing entities, settings, Bluetooth write modes, and automation behavior.

### Validation

- Passed 181 tests and 66 snapshots with 96.09% combined coverage, plus Ruff, mypy, Core alignment, and package validation.
- Verified the published library wheel and a physical three-phase stop/start at 6 A. Automated coverage includes single-phase charging across all supported Bluetooth write modes.

## [0.4.5] - 2026-09-14 (Python library)

### Fixed

- Match charge-start replies to the connector ID reported by telemetry instead of the single-phase or three-phase request selector. This fixes valid three-phase replies being ignored, followed by a false timeout and unnecessary Bluetooth disconnection.
- Correlate replies with the authenticated charger and serialized pending request when connector telemetry is not available yet, without guessing a connector ID from the phase count.
- Preserve the existing single-phase and three-phase start packets and supported Bluetooth write modes. Add debug logging of the response and expected connector ID.

### Validation

- Cover accepted and rejected responses for both phase counts, before and after connector telemetry, and preserve rejection of replies from another charger or a known different connector.
- Exercise single-phase charging with acknowledged-only, unacknowledged-only, and dual-mode GATT characteristics.
- Validate a physical three-phase BS20 stop/start at 6 A: connector 1 acknowledged the unchanged three-phase request in 0.092 seconds, without a forced disconnect.
- Passed 181 tests and 66 snapshots with 96.09% combined coverage, plus Ruff, mypy, Core alignment, and package validation.

## [0.5.1] - 2026-09-14 (HACS integration)

### Changed

- Bump the HACS integration dependency to `besen==0.4.4` so rejected or unconfirmed start-charging requests raise Home Assistant errors. Charging actions are not retried automatically.
- Record the dependency override while preserving the accepted Core source baseline and its alignment checks.

### Validation

- Passed 169 tests and 66 snapshots with 96.09% combined coverage, plus Ruff, mypy, Core alignment, and package validation.
- Physical charger validation through HACS remains pending before the Core dependency update is marked ready for review.

## [0.4.4] - 2026-09-14 (Python library)

### Fixed

- Wait for the charger response before completing a Python library start-charging request, and raise `CommandFailed` for reported rejection codes, disconnection, or a missing response.
- Serialize start-charging requests and retire the Bluetooth session after a timeout or cancellation so a late response cannot complete the next request. Do not retry the charging action automatically.

### Validation

- Add coverage for accepted and rejected requests, unknown error codes, unrelated responses, concurrent requests, transport failures, disconnection, cancellation, and late replies from a retired connection.
- Passed 169 tests and 66 snapshots with 96.09% combined coverage, plus Ruff, mypy, Core alignment, and package validation. Physical charger validation of response timing remains pending.

### Packaging

- Publish Python library releases with `library-vX.Y.Z` tags independently of the HACS integration version.

## [0.5.0] - 2026-09-14

### Changed

- Aligned the HACS integration with Home Assistant Core commit `1d38f3627ba11a1951784d93eb9f1ae019bd547e`, including PR #180888 and the earlier charging-current, status-sensor, and hardware-variant changes.
- Adopted Core setup, translated states, unknown-value handling, availability, entity defaults, and charger-screen temperature-unit control.
- Preserved existing entries and charging-current entity IDs through an upgrade adapter.
- Required Home Assistant 2026.9.2 or later for the custom integration.
- Kept the communication library unchanged at `besen==0.4.2`; separated HACS release numbering from Python library publishing.

### Breaking

- Removed language selection, charger-name editing, LCD brightness, RSSI/system-time/software-version sensor entities, the sync-clock option, and custom reauthentication, reconfiguration, diagnostics, and repair flows to match Core.
- Replaced raw status strings and temperature options with Core's stable lowercase IDs. Update automation comparisons and select action values as described in the upgrade guide.

### Validation

- Replaced lightweight integration stubs with Core-derived Home Assistant tests and added coverage for upgrades, entity identity preservation, and repeated setup.
- Added a recorded Core baseline and an automated check for unintended divergence.

## [0.4.3] - Withdrawn 2026-09-11

- Withdrawn the September 9 release following a report that initial connection no longer succeeds. A regression is suspected but has not been confirmed.
- Reverted the automatic service-cache clearing and discovery retry changes. Restored 0.4.2 as the latest supported release.
- Kept the remaining connection instability under investigation pending testing with improved Bluetooth reception.

## [0.4.2] - 2026-09-08

### Fixed

- Use acknowledged Bluetooth writes when the charger only advertises that write mode, including the single-phase BS20 variant reported in issue #1. Preserve unacknowledged writes on boards that support them.
- Select a complete, usable notification/write characteristic pair from discovered GATT characteristics instead of relying on service prefixes or assuming the old-board UUIDs exist.
- Report discovered service UUIDs and characteristic properties in debug logs when no supported pair is found.

### Validation

- Added regression coverage for single-phase login and commands, all supported write modes, reconnects, and missing or unusable characteristics.
- Full connection and charging validation on the reporter's single-phase hardware remains pending.

### Documentation

- Clarified the shared library and full-feature HACS release workflow on `main`, independent of selective Home Assistant Core submissions.
- Corrected the custom integration's sensor names and enabled defaults, and documented upgrades from the legacy `besen_bs20` domain.

## [0.4.1] - 2026-08-30

### Fixed

- Keep LCD brightness, language, and temperature unit state in sync after successful configuration commands.

## [0.4.0] - 2026-08-29

### Added

- Added session energy parsing for charging status commands 5 and 6.

### Changed

- Replaced the misleading `current_energy` and `current_amount` fields with `power`, `total_energy`, and `session_energy` fields that match the charger protocol.
- Return `None` for invalid temperature values and reject incomplete status payloads.
- Parse three-phase data from the protocol's exact 33-byte payload length.
- Updated the bundled Home Assistant custom integration to use the corrected telemetry fields and entity names.

## [0.3.4] - 2026-08-21

### Fixed

- Fixed reconnect handling when a charger keeps its previous application session after the Bluetooth connection is interrupted.
- Prevented duplicate login packets, stale callbacks, and incomplete cleanup from causing reconnect loops.

## [0.3.3] - 2026-07-30

### Fixed

- Updated project, documentation, badge, and contribution links after renaming the GitHub repository to `moryoav/besen`.

## [0.3.2] - 2026-07-06

### Fixed

- Replaced relative README links with absolute GitHub links so the PyPI project description does not point to missing `pypi.org/project/besen/...` pages.

## [0.3.1] - 2026-07-06

### Changed

- Replaced the PyPI-facing README with Python library usage and API documentation.
- Moved the Home Assistant custom integration README content to `docs/home-assistant-custom-integration.md`.

## [0.3.0] - 2026-07-06

### Changed

- Renamed the published Python distribution and import package from `besen-bs20` / `besen_bs20` to `besen`.
- Renamed the public Python client/data/error API to `BesenClient`, `BesenData`, and `BesenError`.
- Renamed the bundled Home Assistant custom integration domain from `besen_bs20` to `besen` and updated it to depend on `besen==0.3.0`.

## [0.2.2] - 2026-07-02

### Changed

- Corrected the displayed Celsius temperature-unit spelling while keeping the legacy `Celcius` command input as an alias.

## [0.2.1] - 2026-07-02

### Changed

- Limited repeated BLE unavailable watchdog warnings so Home Assistant logs are not flooded while the charger is unreachable.

## [0.2.0] - 2026-07-02

### Added

- Added a `besen-bs20` Python package containing the async BLE client, protocol parser, data models, and exceptions.
- Added package build validation to CI and PyPI trusted publishing to the tag release workflow.

### Changed

- Updated the Home Assistant integration to depend on `besen-bs20==0.2.0` instead of carrying protocol/client code inside `custom_components`.

## [0.1.9] - 2026-06-21

### Changed

- Prepared the README for HACS default submission by separating badges from the title and removing maintainer-only notes.

## [0.1.8] - 2026-06-20

### Changed

- Clarified that the integration is an unofficial community project with no BESEN affiliation or endorsement.
- Added stronger at-your-own-risk and liability disclaimer language for EV charger control.

## [0.1.7] - 2026-06-20

### Added

- Added strict mypy validation to CI and marked the integration as typed with `py.typed`.
- Added broad unit coverage for config flow, setup/unload, coordinator, entities, diagnostics, repairs, protocol parsing, and the fake BLE client paths.

### Changed

- Tightened type annotations across the integration and enabled an enforced 95% coverage gate.
- Updated quality-scale tracking for strict typing and test coverage.

## [0.1.6] - 2026-06-20

### Added

- Added README guidance for migrating from evseMQTT before installing the native integration.
- Added a link to the official Besen BS20 EV Charging Station product page.

### Changed

- Replaced generated brand images with the BESEN company logo.
- Aligned the Home Assistant manifest version metadata with the release version.

## [0.1.5] - 2026-06-20

### Fixed

- Matched entity display names to evseMQTT MQTT discovery labels, including phase voltage and amperage sensors.

## [0.1.4] - 2026-06-20

### Added

- Added community health documents, issue templates, and pull request template.
- Added `NOTICE.md` and restored canonical MIT license text for GitHub license detection.
- Increased BLE setup connection timeout/retries and added redacted setup diagnostics.
- Report missing active Bluetooth paths as `no_connectable_path` and document evseMQTT bridge contention.

## [0.1.3] - 2026-06-20

### Fixed

- Removed the unsupported `domains` key from `hacs.json` so HACS validation can pass.

## [0.1.2] - 2026-06-20

### Added

- Added README status badges and My Home Assistant install/configuration buttons.
- Added HACS and hassfest validation workflows.

## [0.1.1] - 2026-06-20

### Fixed

- Fixed the tag-triggered GitHub release workflow changelog extraction.

## [0.1.0] - 2026-06-20

### Added

- Initial native Home Assistant custom integration for Besen BS20 chargers.
- BLE protocol client based on the MIT-licensed `slespersen/evseMQTT` project.
- Home Assistant config flow with Bluetooth discovery, manual setup, reauthentication, and reconfiguration.
- Sensor, switch, number, select, and text platforms.
- Diagnostics and repair issue helpers.
- HACS metadata and local Home Assistant brand assets.
- CI for linting and tests.

### Known Limitations

- Hardware validation with a real Besen BS20 over ESPHome Bluetooth proxy is still required.
- Test coverage is currently protocol-focused; broader fake-BLE and Home Assistant config-flow coverage is planned.
- Firmware updates, charging history, Wi-Fi setup, device reset, and password reset are not implemented.
