# Home Assistant Core alignment

The checksum inventory records which files Besen Local inherited from Home Assistant Core and why others have changed. The release history below describes the earlier Besen custom package. See the [current README](../README.md) for setup and supported features.

## Baseline

HACS 0.6.2 records Home Assistant Core commit `51489b4f27af336736036bb3d6393cdf08b658e0`, merged in [PR #187382](https://github.com/home-assistant/core/pull/187382), as its baseline. It includes the published `besen` 0.6.1 dependency, scheduled charging, diagnostics and session sensors. LAN runtime and verified transport reconfiguration are documented development differences for this HACS release. `core-baseline.json` pins every accepted file and each difference by checksum.

I backported the connection and identity fixes reviewed in [Core PR #187911](https://github.com/home-assistant/core/pull/187911) into HACS 0.6.1. These changes protect overlapping configuration flows, cancellation and cleanup, preserve charger identity during PIN recovery, and reject duplicate chargers at startup. The LAN changes remain documented development differences until the Core PR is merged.

## Alignment inventory

LAN changes in 0.6.0 cover transport setup, configuration forms, shared listener lifecycle, serial identity and host redaction. They do not include Wi-Fi credential provisioning, automatic Bluetooth fallback or an Active connection sensor. Manifest metadata is also recorded explicitly in the inventory. HACS 0.6.2 restores the Core baseline's `StateType` import from `homeassistant.helpers.typing` for Home Assistant 2026.11 compatibility, so `sensor.py` no longer needs an override. See [LAN setup](lan.md).

| Area | Previous HACS 0.4.2 | Core baseline and alignment |
| --- | --- | --- |
| Setup | Free-text address, separate sync-clock setting, `isdigit()` PIN validation | Discovered-device selection, Core clock behavior, decimal PIN validation |
| Entry lifecycle | Custom runtime wrapper, cleanup and repair handling | Core coordinator lifecycle, error translations, and availability checks |
| Charging control | Charge switch and charge-amps number | Core charge switch and charging-current number; migrate the number unique ID while retaining its entity ID |
| Temperature display | Raw Celsius/Fahrenheit options | Core `celsius`/`fahrenheit` option IDs and translated labels; changes the charger screen only |
| Status sensors | Raw protocol strings, including undocumented placeholders | Core translated state IDs, `None` for unknown values, and Core diagnostic defaults |
| Telemetry | Power, energy, temperatures, phase readings | Keep the same Core measurements and phase-dependent entity creation |
| Extra controls | Language, device-name editing, LCD brightness | Remove from the custom integration |
| Extra sensors | RSSI, system time, software-version entity | Remove from the custom integration; firmware remains device metadata |
| Extra flows | Reauthentication, reconfiguration, downloadable diagnostics, custom repairs | Remove features absent from Core; delete obsolete custom repair issues on upgrade. HACS 0.5.4 restores PIN reauthentication ahead of Core. HACS 0.5.8 removes the reconfiguration restored in 0.5.7 because Core marks it exempt |
| Tests | Integration internals mocked with lightweight stubs | Port Core integration tests to the custom-integration test harness; add upgrade coverage; library tests moved to [moryoav/py-besen](https://github.com/moryoav/py-besen) |
| Dependency | `besen==0.4.2` | HACS 0.5.4 uses `besen==0.4.7` for start-charging response handling, outage logging, and PIN rejection state; HACS 0.5.9 uses `besen==0.4.8` for session fields; HACS 0.5.10 requires `besen` 0.4.9 or later for scheduled and time-limited starts; HACS 0.5.11 requires `besen` 0.4.10 or later for the charging current, current state, and finished-session fixes; the pinned Core baseline uses `0.4.2` |
| Packaging | HACS and library shared release numbering | HACS 0.5.4 and Python library 0.4.7 have independent releases; the library moved to [moryoav/py-besen](https://github.com/moryoav/py-besen) after 0.4.8 |

## Necessary differences from Core

- HACS 0.5.4 through 0.5.8 use `besen==0.4.7` for start-charging response handling, outage logging, and PIN rejection state while the pinned Core baseline uses `0.4.2`. HACS 0.5.9 uses `besen==0.4.8`, which adds the session fields. This exact dependency override is recorded in `core-baseline.json`. Published HACS 0.5.0 keeps its original 0.4.2 dependency.
- HACS 0.5.4 restores PIN reauthentication ahead of Core, so `config_flow.py`, `coordinator.py`, `quality_scale.yaml`, and `strings.json` differ from the baseline. `core-baseline.json` keeps the Core checksums and records each file's checksum and reason as a development override; any other change still fails the alignment check. The `config_flow.py` override also rejects PINs with non-ASCII digits, and the `quality_scale.yaml` override matches Core's current checklist. The overrides can be removed once a Core PR adopts these changes.
- HACS 0.5.9 adds five read-only session sensors ahead of Core, so `sensor.py` is also a development override and the `strings.json` override also names these sensors. See [session-sensors.md](session-sensors.md).
- HACS 0.5.10 adds the **Start charging** action ahead of Core and requires `besen` 0.4.9 or later for it. `services.py` and `services.yaml` are recorded as new files, `__init__.py`, `switch.py`, and `icons.json` become development overrides, and the `coordinator.py`, `strings.json`, and `quality_scale.yaml` overrides also cover the action. See [scheduled-charging.md](scheduled-charging.md).
- HACS 0.5.11 requires `besen` 0.4.10 or later. The `sensor.py` and `strings.json` overrides also rename the Charging status state `canceled` to `scheduled` and show Scheduled start and Charging time limit only while a schedule is pending or a session is running.
- HACS 0.5.13 requires `besen` 0.4.11 or later and reads normalized schedule values directly, matching [Core #186783](https://github.com/home-assistant/core/pull/186783). The library handles inactive fields and stale session reports; the custom schedule filter is removed.
- HACS 0.5.14 requires `besen` 0.5.0 or later and consumes its corrected `Scheduled` label directly. The sensor still reports `scheduled`. [Core #186968](https://github.com/home-assistant/core/pull/186968) tracks the matching Core update. Update the HACS integration and library together.
- Custom manifest version, repository documentation and issue links, bundled branding, and English translations.
- A small upgrade adapter fills the name missing from old manual entries, retires the old sync-clock option and repair issues, and migrates the charging-current unique ID. Existing entity IDs, names, history, and user-selected enabled states are retained. Removed entities can remain as unavailable registry entries until users remove them.
- Home Assistant 2026.9.2 or later is required by this release and is the integration test baseline. The Python library, now maintained in moryoav/py-besen, retains Python 3.12 compatibility.
- Home Assistant Core code retains its Apache 2.0 license; the communication library in moryoav/py-besen remains MIT licensed.

## Upgrade notes

Besen Local 1.1.0 bundles the `besen` 0.7.0 client. Development overrides
cover the private client imports, the stop-reason sensor and its translations
and icon, diagnostic redaction, and preserving the last observed record
across transport changes.

Status sensor states and temperature options now use Core's stable lowercase IDs. Automations comparing raw values such as `Start`, `Connected Locked`, or `Fahrenheit` must use the corresponding Core IDs (`start`, `connected_locked`, `fahrenheit`). Existing entity IDs are retained where possible; new installations use Core names and defaults.

Language, device-name editing, brightness, extra sensors, and the old configuration/diagnostics flows are intentionally removed. The old clock option is ignored and removed; Core's default clock synchronization applies.

HACS 0.5.4 waits for the charger response before completing a start-charging request and reports rejection, disconnection, or a missing response as an error. It retires the connection after a timeout or cancellation to prevent late responses from completing a later request. Charging actions are not retried automatically. The library fix was verified with a physical three-phase stop/start at 6 A and automated single-phase tests covering all supported Bluetooth write modes. Reply matching uses the reported connector ID rather than the phase selector. [Core PR #182194](https://github.com/home-assistant/core/pull/182194) tracks the dependency update.

Library 0.4.6 logs one `INFO` message when a previously usable charger becomes unavailable and one when Bluetooth and authentication are both restored, as required by Home Assistant's `log-when-unavailable` rule. A PIN rejected while reconnecting is reported with one warning per outage. The logging lives in the library, so no Core-aligned integration file changes.

HACS 0.5.4 restores PIN reauthentication with library 0.4.7. When the charger explicitly rejects the saved PIN during setup or reconnection, Home Assistant opens a reauthentication prompt. The replacement PIN is validated with the same charger before the existing entry is updated and reloaded, so entity IDs, history, names, and options are retained. Automatic reconnect attempts pause after a rejection, and Bluetooth outages or incomplete logins never ask for a PIN. Reconfiguration, diagnostics, and custom repair flows remain removed. The integration's quality scale checklist marks `reauthentication-flow` and `action-exceptions` done; the manifest tier remains Bronze until Core accepts Silver.

HACS 0.5.7 briefly restored PIN reconfiguration. Core then marked `reconfiguration-flow` exempt for Besen in [Core PR #183626](https://github.com/home-assistant/core/pull/183626): the Bluetooth address is the unique ID, and a changed PIN is handled by the reauthentication flow. HACS 0.5.8 removes the reconfigure step and records the same exemption, so its quality scale checklist matches Core. The rejection of PINs with non-ASCII digits from 0.5.7 stays. Custom repair flows remain removed.

Core then marked `repair-issues` exempt in [Core PR #183733](https://github.com/home-assistant/core/pull/183733) and promoted Besen to Platinum in [Core PR #183742](https://github.com/home-assistant/core/pull/183742). HACS 0.5.9 mirrors both in `quality_scale.yaml` and the manifest.

HACS 0.5.9 also adds five read-only session sensors with library 0.4.8: Session start and Session duration are enabled by default, and Session current limit, Scheduled start, and Charging time limit are disabled by default. Existing entities, settings, and charging commands are unchanged. See [session-sensors.md](session-sensors.md).

HACS 0.5.10 adds the **Start charging** action (`besen.start_charging`) with library 0.4.9. It starts a session at a later time, for a limited time, or both, and targets the **Charge** switch. The switch itself, the other entities, and existing automations are unchanged. The quality scale checklist marks `action-setup` and `docs-actions` done, because the integration now defines a custom action. See [scheduled-charging.md](scheduled-charging.md).

HACS 0.5.11 requires library 0.4.10. A start no longer falls back to the charger's maximum current when the charger has not reported its charging current; the start fails instead, and the library asks the charger again. The **Current state** sensor was one state ahead and now matches the charger. The **Charge** switch and the action work again after a finished session, because the library sends the stop the charger needs first. The **Charging status** state `canceled` is renamed `scheduled`, so automations that use it need the new value. **Scheduled start** and **Charging time limit** are unknown unless a schedule is pending or a session is running, because the charger keeps reporting them after a cancel.
