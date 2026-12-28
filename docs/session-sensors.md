# Session sensors

The custom integration reports timing and limits for the current or most
recently completed charging session, alongside Session energy and the last
observed stop reason. These sensors support single- and three-phase chargers.

| Entity name | Native value | Default | Meaning |
| --- | --- | --- | --- |
| Session start | Timestamp | Enabled | When the charger started the session. Power delivery can begin later. Attributes contain `session_id` and, when enabled, `started_by`. |
| Last session stop reason | Enum | Enabled | Why the last session observed by this client ended. Attributes contain `session_id`, `stop_reason_code`, `started_at` and `ended_at`. When enabled, they also contain `started_by` and `stopped_by`. |
| Session duration | Seconds | Enabled | Elapsed session time reported by the charger, not a locally running timer. |
| Session current limit | Amperes | Disabled | Current limit recorded for the session, separate from the **Charging current** setting. |
| Scheduled start | Timestamp | Disabled | Start time of a scheduled (delayed) session. For an immediate start, the time the start was requested. Unknown unless a schedule is pending or a session is running. |
| Charging time limit | Minutes | Disabled | Time after which the charger ends the session. Unknown when there is no limit, and unless a schedule is pending or a session is running. |

Enable the disabled sensors from the charger's device page if you use them.
Sessions started with the **Charge** switch are immediate and set no time limit,
so their Scheduled start is the time of the start request and Charging time
limit stays unknown. A scheduled start or a time limit appears when one is set
with the [Start charging action](scheduled-charging.md), available from HACS
0.5.10, or elsewhere, such as in the vendor app. The charger firmware calls a
scheduled start a "reservation".

The last reported values remain after a session ends, except for Scheduled start
and Charging time limit. The charger keeps reporting those two after a schedule
is cancelled or a session has finished, so from HACS 0.5.11 they are shown only
while a schedule is pending or a session is running. The sensors are unknown
before the first session report. Zero duration remains a valid zero; unset
timestamps and unset or unlimited limits are unknown instead of dates or large
numbers. A later report without these values clears them. All sensors become
unavailable when the connection or authentication is lost. The sensors add no
polling and no charging commands.

## Last session stop reason

**Last session stop reason** reports readable states such as **Stopped by
software**, **Stopped by button**, **Car finished charging** and **Cable
unplugged**. It is separate from the active session and does not replace Session
energy or Session duration. An unknown numeric reason is shown as **Unrecognized
reason**, with the original code in `stop_reason_code`.

The last reason starts unknown after setup, reload or restart and updates when
a `0x0009` end record arrives. A reconnect or automatic transport handover
keeps the last observed record. The sensor is unavailable while the charger
is disconnected. The sensor shows reports observed during this run.

Two sessions can have the same reason and ID. Use the sensor's `ended_at`
attribute to trigger an automation when the reported end time changes. Some
reports omit the end time. Phone-app clock adjustments can affect how firmware
times compare with local wall time.

## Session starter and stopper

**Show session starter and stopper** is off by default for new and upgraded
chargers. Enable it during setup, in **Configure**, or in **Reconfigure** >
**Session starter and stopper** to show the original values the charger reports.

Users who can read the sensors can see these values while the option is on.
A value can identify a phone or RFID card, and Home Assistant can store it in
Recorder. Diagnostic downloads redact those values. Changing the setting
reloads an existing charger entry. Turning it off hides the attributes again.

### Recorder history

Identifiers already saved by Recorder can remain in its database until the
old entries are purged. The optional `recorder.purge_entities` action deletes
recorded history for the selected sensors. See [Recorder retention settings](https://www.home-assistant.io/integrations/recorder/#customizing-the-recorder-configuration)
and [Purge Recorder entities](https://www.home-assistant.io/actions/recorder.purge_entities/).

## Protocol and validation

The existing parser handles both current (`0x0005`) and completed (`0x0006`)
session reports, requiring at least 74 payload bytes. Session energy decoding
and the existing electrical and status sensors are unchanged.

| Field | Payload bytes (zero-based, end exclusive) |
| --- | --- |
| Charging time limit, minutes | `[20:22]` |
| Scheduled start timestamp | `[26:30]` |
| Session current limit | `[46:47]` |
| Session start timestamp | `[47:51]` |
| Elapsed duration, seconds | `[51:55]` |
| Session energy (existing) | `[63:67]` |

The field layout was cross-checked against
[EVSEMaster's parser](https://github.com/RafaelSchridi/evsemaster/blob/main/evsemaster/protocol.py).
Timestamps are decoded as UTC Unix epochs and returned to Home Assistant as
timezone-aware datetime values. This is the format the library writes when it
syncs the charger clock and requests charging, so a written time decodes to the
same instant. The older `bytes_to_timestamp` helper shifts values by eight hours
minus the local UTC offset and is not used for these sensors. Clock
synchronization is unchanged, and EVSEMaster's per-device clock-skew
compensation is not added. A session started while the vendor app, rather than
Besen, last set the charger clock may therefore show an offset time.

Library tests cover both report types, packet framing, extended and truncated
payloads, sentinel values, timestamp round trips, and model merging. The Home
Assistant tests add the sensors to the sensor platform snapshots and cover push
updates and the disabled-by-default sensors. The packet fixtures are synthetic,
not device captures. Compare the timestamps, elapsed time, current limit, and
any scheduled start with the vendor app on a real charger.

The bundled `besen` 0.7.0 client supplies session identity from live/completed
reports and the end reason and start/end times from `0x0009`. It filters
duplicate and interleaved copies using a bounded cache, including record times
so reused IDs do not hide another session. This integration adds no charger
commands. Protocol and integration tests use synthetic data checked against
the native app layout; physical validation of this implementation is pending.

## Development notes

HACS 0.5.9 adds these sensors. HACS 0.5.13 requires library 0.4.11 or later,
which clears inactive schedule values and ignores stale session reports.
The integration reads these normalized values directly.
HACS 0.5.14 requires library 0.5.0 or later and reads its corrected `Scheduled`
charging status directly; the Home Assistant sensor still reports `scheduled`.
Update through HACS and restart Home Assistant to upgrade both together.
For development and tests, install the dependencies as described in
[CONTRIBUTING.md](../CONTRIBUTING.md#development-setup).

The pinned Home Assistant Core baseline does not contain these sensors yet.
`core-baseline.json` retains its original Core hashes, records `sensor.py` as a
hash-checked development override, and extends the existing `strings.json`
override with the five sensor names. The alignment check remains strict for all
other source files and for the exact contents of those overrides.
