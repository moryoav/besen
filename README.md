# Besen / EVSEMaster for Home Assistant

[![GitHub Release][release-badge]][release-url]
[![HACS][hacs-badge]][hacs-url]
[![CI][ci-badge]][ci-url]
[![License][license-badge]](#attribution-and-license)

---

## ❤️ Help support this project

<p>
  <a href="https://ko-fi.com/Y5B124NZ2L"><img src="https://storage.ko-fi.com/cdn/kofi3.png?v=6" alt="Support me on Ko-fi" height="36"></a>
  &nbsp;
  <a href="https://github.com/sponsors/moryoav"><img src="https://img.shields.io/badge/Sponsor_on_GitHub-EA4AAA?style=for-the-badge&amp;logo=githubsponsors&amp;logoColor=white" alt="Sponsor on GitHub" height="36"></a>
</p>

Support ongoing development and maintenance by donating on Ko-fi or sponsoring the project on GitHub. Bug reports, compatibility feedback, and contributions are welcome too.

---

Control and monitor Besen EV chargers locally over Bluetooth Low Energy or your LAN, without a cloud service. Chargers that use the EVSEMaster app may also work.

This repository contains the **Besen Home Assistant integration**, installable through HACS. Communication with the charger is handled by the [**`besen` Python package**](https://github.com/moryoav/py-besen), which also powers the built-in Besen integration in Home Assistant Core.

## Which version should I use?

| Installation | Best for | How updates arrive |
| --- | --- | --- |
| **Built-in Home Assistant integration** | Users who prefer stability and the normal Home Assistant release cycle. | Included in Home Assistant; updated with Home Assistant Core. No HACS required. |
| **HACS custom integration** | Users who want new features and fixes sooner. | Releases from this repository, installed and updated through HACS. |

New features and fixes are developed here first, then submitted to Home Assistant Core. HACS releases can make them available before they complete Core review and reach a Home Assistant release. The two versions do not necessarily have the same features at the same time.

**For most users, start with the built-in integration.** Choose HACS for earlier access to changes and be prepared to report issues. Python developers can go straight to [Python package](#python-package).

## Supported chargers and prerequisites

I tested this integration with a **Besen BS20** that uses EVSEMaster. The integration supports single-phase and three-phase charger data.

The [community compatibility thread](https://community.home-assistant.io/t/electric-vehicle-wall-chargers-looking-for-testers/1026962) lists these potential EVSEMaster chargers. Compatibility can depend on the model, firmware and connection type.

| Brand | Models to test |
| --- | --- |
| Telestar | EC 311 S, EC 311 S6 |
| Morec | MC20CAPP, MC20AAPP, F30APP, WB20AAPP |
| evseODM | EVSEMaster-enabled chargers from evse.com |
| ESM | ESM11WALLKFW |
| Wissenergy | 7.4 kW wallbox, CC30 11 kW |
| EV Power | SlimLine Smart 7 kW, SlimLine Smart 22 kW (New Zealand) |
| Ocular | OC20, LTE Plus |
| Besenergy | BC-T1-APP-32 |
| Besen | BS30, BS40, SQ20, CC40 (check that your unit uses EVSEMaster) |

Some Besen models also come in [EVSE Pro configurations](https://www.besen-group.com/app-ev-charger/). If you try the integration, share your model, app name, firmware version and test results in the community thread. Reports of chargers that could not connect are useful too.

Before setup, have:

- The charger's **6-digit PIN**.
- For Bluetooth: a charger that advertises a name starting with `ACP#` and a supported Bluetooth adapter or an **ESPHome Bluetooth proxy with active connections enabled** within range. Disconnect any phone app, MQTT bridge, or other client already connected to the charger.
- For LAN: a charger already connected to Wi-Fi, its IP address or hostname, and UDP connectivity between the charger and Home Assistant. A Bluetooth adapter is not needed for LAN control.

## Installation

### Option 1: Built-in Home Assistant integration

**Recommended for stability.** Besen is included in Home Assistant starting with **2026.9**. Use an up-to-date Home Assistant release; you do not need HACS or a manual package installation.

[![Add Besen to Home Assistant][ha-install-badge]][ha-install-url]

1. Click the button above, or open **Settings** > **Devices & services** > **Add integration** and search for **Besen**.
2. Follow the setup flow and enter the charger's Bluetooth PIN. You can also configure a charger from its discovery card.
3. Install future updates through the normal Home Assistant update process.

See the [official Besen documentation](https://www.home-assistant.io/integrations/besen/) for the functionality available in the built-in version.

### Option 2: HACS custom integration

**For earlier access to new features and fixes.** The current HACS release requires **Home Assistant 2026.9.2 or newer**. Check [release notes][release-url] for the requirements of the version you install.

Install and configure [HACS](https://www.hacs.xyz/docs/use/) first, then add this repository:

[![Open Besen in HACS][hacs-install-badge]][hacs-url]

1. Click the button above and add/open **Besen** in HACS. Alternatively, open **HACS** > **⋮** > **Custom repositories**, add `https://github.com/moryoav/besen`, and select type **Integration**.
2. Find **Besen** in HACS and download the latest release.
3. **Restart Home Assistant.**
4. For a new setup, click the button below or open **Settings** > **Devices & services** > **Add integration** > **Besen**. Select a discovered Bluetooth charger or enter the address of a charger already connected to your LAN, then enter its PIN.

[![Add Besen to Home Assistant][ha-install-badge]][ha-install-url]

**Already using the built-in Besen integration?** Keep your existing entry. After installing through HACS and restarting, the custom integration takes precedence. Do not add a second entry for the same charger.

<details>
<summary>Manual installation instead of HACS</summary>

Download a release from [GitHub Releases][release-url], and copy its `custom_components/besen` directory into your Home Assistant configuration directory as `/config/custom_components/besen`. The file `/config/custom_components/besen/manifest.json` must exist. Restart Home Assistant, then complete setup as above. Update this copy manually when installing a newer release.

</details>

## LAN setup and changing the connection

For an existing charger, open **Settings** > **Devices & services** > **Besen** > the entry's **⋮** menu > **Reconfigure** > **Use LAN**. Enter its IP address or hostname and the same 6-digit charger PIN. Home Assistant checks authenticated status and a heartbeat before saving the new connection. The existing entry, entities, history and automations are kept. Use **Reconfigure** > **Use Bluetooth** to switch back when a Bluetooth address is already saved.

If the charger is not on Wi-Fi yet, select **Set up Wi-Fi** during Bluetooth setup, or **Reconfigure** > **Set up or change Wi-Fi** on an existing entry with a known Bluetooth address. Enter the 2.4 GHz network details. Besen sends these over Bluetooth, then verifies the same charger over LAN. The network details are not stored in Home Assistant.

Allow inbound UDP **28376** to Home Assistant and outbound UDP to the charger, normally **7248**. A DHCP reservation is recommended. Container networking, VLANs and firewalls must allow replies and charger announcements to reach Home Assistant. See [LAN setup and troubleshooting](docs/lan.md).

Each charger uses one active connection at a time. If LAN goes down and the charger has a saved Bluetooth address, Besen can switch to Bluetooth through a reachable adapter or proxy. It returns to LAN when it verifies the connection again. Entries added directly over LAN keep retrying LAN.

## Features

The following describes the **integration in this repository**. The built-in version depends on your Home Assistant release and may not yet expose all of these entities.

| Control | Purpose |
| --- | --- |
| **Charge** switch | Start or stop charging, at the current set by **Charging current**. |
| **Charging current** number | Set the current limit from 6 A to the charger's reported maximum, with a 32 A fallback when no maximum is reported. |
| **Temperature unit** select | Choose Celsius or Fahrenheit on the charger's screen. This does not change Home Assistant's temperature units. |

| Sensors | Availability on a new installation |
| --- | --- |
| Charging power, total energy, session energy | Enabled by default. |
| Session start, session duration | Enabled by default. See [session sensors](docs/session-sensors.md). |
| Internal temperature, charging status, charging message | Enabled by default. |
| Active connection | Diagnostic entity showing Wi-Fi, Bluetooth, or Disconnected. Enabled by default. |
| Session current limit, scheduled start, charging time limit | Disabled by default. |
| External temperature, error state, plug state, output state, current state | Diagnostic entities; disabled by default. |
| L1 voltage and current; L2/L3 voltage and current on three-phase chargers | Diagnostic entities; disabled by default. |

Enable optional entities from the charger's device page. Use **Total energy** for cumulative consumption in the Energy dashboard; **Session energy** can reset between charging sessions.

Use standard Home Assistant actions such as `switch.turn_on`, `switch.turn_off`, `number.set_value`, and `select.select_option` in automations. Temperature-select action values are `celsius` and `fahrenheit`.

### Scheduled and time-limited charging

The **Start charging** action (`besen.start_charging`) starts charging at a later time, for a limited time, or both. It targets the charger's **Charge** switch and has two optional fields:

| Field | Purpose |
| --- | --- |
| `start` | When the charger starts charging, at most 24 hours ahead. A time without a UTC offset is in your Home Assistant time zone. Leave it out to start now. |
| `duration` | How long the charger charges before it ends the session, in whole minutes, from 1 minute. Leave it out for no time limit. |

```yaml
action: besen.start_charging
target:
  entity_id: switch.garage_charge
data:
  start: "2026-10-02 01:00:00"
  duration:
    hours: 3
```

The schedule is stored on the charger, which holds one schedule at a time and accepts it with or without a vehicle connected. While it is pending, the **Charge** switch stays off, **Charging status** shows **Scheduled**, and the **Scheduled start** and **Charging time limit** sensors show what the charger accepted. To cancel it, use the `switch.turn_off` action on the **Charge** switch. The switch is already off while a start is scheduled, so its toggle on a dashboard cannot send that command.

The action fails with an error when the start time is not in the future, is more than 24 hours ahead, or the charger rejects the request. The charger rejects a new start while a schedule is pending or a session is charging, so cancel or stop first. See [scheduled charging](docs/scheduled-charging.md).

Updates arrive through local Bluetooth notifications or LAN UDP messages, depending on the selected connection. The integration reconnects when needed. Entities become `unavailable` while disconnected or unauthenticated; missing or unsupported readings appear as `unknown`.

Wi-Fi provisioning, PIN/device resets, charging-history downloads, firmware updates, and safety-certified load balancing are not provided by this integration.

## Updates and switching versions

**Built-in:** update Home Assistant. **HACS:** install the update in HACS, then restart Home Assistant. Read the [release notes][release-url] and [changelog](https://github.com/moryoav/besen/blob/main/CHANGELOG.md) before upgrading.

**Returning from HACS to the built-in version:** make a backup and check that your installed Home Assistant release supports the features you need. Remove the downloaded Besen custom integration through HACS, or remove `/config/custom_components/besen` for a manual installation, then restart Home Assistant. Keep the existing Besen entry in **Devices & services**; deleting it is not part of switching versions. Features not yet included in that Core release will no longer be available, so check affected dashboards and automations.

## Troubleshooting

### Download diagnostics

Open **Settings** > **Devices & services** > **Besen**, open the menu for your charger entry, and select **Download diagnostics**.

The download contains charger model and firmware details, settings, readings, and connection/authentication status. The PIN, Bluetooth address, serial number, and charger names are redacted. Raw command replies and free-text error messages are excluded because they can contain private information.

Diagnostics use cached data and do not send commands, reconnect, or interrupt charging. If setup never completed, only the redacted configuration is returned. Review the downloaded file before attaching it to an issue.

### Charger not discovered or no connectable Bluetooth path

Check **Settings** > **Connectivity** > **Bluetooth** > **Advertisement monitor** for an `ACP#...` device. Confirm that your proxy is connected to Home Assistant and supports active connections. Move it closer to the charger and disconnect other apps or bridges holding the charger's connection.

### Entities become unavailable

Check Bluetooth's **Connection monitor**, signal quality, and the proxy's available active-connection slots. Review the Home Assistant log for connection or authentication errors. For a persistent problem, enable debug logging for Besen, reproduce the issue, and review the logs before sharing them.

### PIN rejected

Use the current 6-digit charger PIN. If Home Assistant asks you to reauthenticate, enter it in that prompt. The existing entry is kept, so there is no need to delete and re-add the integration. After changing the PIN on the charger, reload the Besen entry to get the prompt right away.

### HACS installation does not appear

Confirm that Home Assistant meets the release's minimum version, that `/config/custom_components/besen/manifest.json` exists, and that you restarted Home Assistant. Check the log for dependency or import errors.

## Python package

The reusable async Python client is developed in [moryoav/py-besen](https://github.com/moryoav/py-besen) and published on [PyPI][pypi-url]. It provides BLE connection management, PIN authentication, typed state updates, and charger commands for applications outside Home Assistant as well.

Read its [README](https://github.com/moryoav/py-besen#readme) for installation, a working example, lifecycle and control methods, state fields, exceptions, and Bluetooth connection notes. Library capabilities are not a promise that an equivalent Home Assistant entity exists.

## Feedback and contributions

For HACS bugs, feature requests, and charger compatibility reports, [open an issue](https://github.com/moryoav/besen/issues/new/choose). Include your charger model, Home Assistant version, whether you use Core or HACS, and relevant release versions. Do not include PINs or other private information in reports or logs.

For a problem with the built-in integration, use the issue-reporting link in the [official Besen documentation](https://www.home-assistant.io/integrations/besen/). Report Python package bugs in [moryoav/py-besen](https://github.com/moryoav/py-besen/issues).

Developers can refer to [CONTRIBUTING.md](https://github.com/moryoav/besen/blob/main/CONTRIBUTING.md) and the [Core alignment inventory](https://github.com/moryoav/besen/blob/main/docs/core-alignment.md).

## Safety

This software controls real electrical equipment and is not a safety controller. Keep the charger's hardware protections, wiring, and current limits appropriate for the installation. Test charging controls manually before relying on automations.

## Attribution and license

The [Python communication library](https://github.com/moryoav/py-besen) is licensed under MIT, with protocol work based on [slespersen/evseMQTT](https://github.com/slespersen/evseMQTT). The HACS packaging and upgrade adapter in this repository are also licensed under [MIT](https://github.com/moryoav/besen/blob/main/LICENSE).

The Core-derived Home Assistant integration and tests are licensed under [Apache 2.0](https://github.com/moryoav/besen/blob/main/custom_components/besen/LICENSE). See [NOTICE.md](https://github.com/moryoav/besen/blob/main/NOTICE.md) for attribution details.

[release-badge]: https://img.shields.io/github/v/release/moryoav/besen?style=flat-square
[release-url]: https://github.com/moryoav/besen/releases
[pypi-url]: https://pypi.org/project/besen/
[hacs-badge]: https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=flat-square
[hacs-url]: https://my.home-assistant.io/redirect/hacs_repository/?owner=moryoav&repository=besen&category=integration
[hacs-install-badge]: https://my.home-assistant.io/badges/hacs_repository.svg
[ha-install-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
[ha-install-url]: https://my.home-assistant.io/redirect/config_flow/?domain=besen
[ci-badge]: https://img.shields.io/github/actions/workflow/status/moryoav/besen/ci.yml?branch=main&style=flat-square&label=CI
[ci-url]: https://github.com/moryoav/besen/actions/workflows/ci.yml
[license-badge]: https://img.shields.io/badge/License-MIT%20%2F%20Apache--2.0-blue.svg?style=flat-square
