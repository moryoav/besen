# LAN setup

The custom integration can use local UDP messages for the same entities and controls as Bluetooth.

## Connect the charger to Wi-Fi

Select **Set up Wi-Fi** during Bluetooth setup, or **Reconfigure** > **Set up or change Wi-Fi** on an existing entry with a saved Bluetooth address. Enter your 2.4 GHz network name and password. Home Assistant sends them over Bluetooth without storing the network name or password in the entry. If you select **Use LAN after setup**, confirm the charger's IP address or hostname on the next screen. Look for its address in your router's connected devices. Home Assistant verifies authenticated LAN status and a heartbeat before saving the connection.

Clear **Use LAN after setup** or select **Use Bluetooth instead** on the address form to finish with Bluetooth control. If verification fails, Home Assistant keeps the saved connection settings. The charger may already have applied the new Wi-Fi credentials. Check that it joined the network and can reach Home Assistant over UDP before retrying.

## Add a charger

Open **Settings** > **Devices & services** > **Add integration** > **Besen Local**. Enter the charger's IP address or hostname and its 6-digit PIN. Leave the Bluetooth device field empty when setting up LAN. The PIN is the one configured on the charger and used for Bluetooth access.

Home Assistant verifies login, current status and a heartbeat before adding the entry. Home Assistant uses the charger serial to prevent duplicate entries.

## Switch an existing charger

Keep its existing entry. Open its **⋮** menu > **Reconfigure** > **Use LAN**, then enter its address and PIN. Home Assistant releases the current connection before checking LAN. Failed or cancelled validation restores the previous connection. The saved transport changes only after verification. Existing entity IDs, device identity and history are preserved.

Home Assistant checks the saved charger serial to prevent switching the entry to a different charger. If its serial has never been learned, connect over Bluetooth once before selecting LAN.

Use **Reconfigure** > **Use Bluetooth** to switch back. This requires a saved Bluetooth address and a reachable adapter or proxy. An entry first added through LAN does not have a Bluetooth address.

## Network requirements

- Allow inbound UDP **28376** to the Home Assistant host. Chargers send replies, status and announcements to this port.
- Allow outbound UDP from Home Assistant to the charger, normally **7248**. The integration learns the current command port from charger messages.
- Use a DHCP reservation or a hostname Home Assistant can resolve. Home Assistant resolves the configured hostname when reconnecting. If you configured an IP address and it changes, update it through **Reconfigure** > **Use LAN**.
- With containers, use networking that delivers UDP replies and announcements to Home Assistant. Check port mapping, host firewalls and VLAN routing if setup times out. The charger's mobile app and other LAN clients must release their connection first.

One listener serves all configured LAN chargers and concurrent setup flows. It routes messages by address and serial and closes after its final user unloads. Bluetooth-only entries do not open the UDP listener.

Only one integration can use UDP **28376** for EVSEMaster LAN control on the Home Assistant host. If [EVSEMaster Home Assistant](https://github.com/RafaelSchridi/evsemaster-homeassistant) or [EVSE Master UDP](https://github.com/jbdelavoix/evsemasterudp) already runs your LAN chargers, you can set up a different charger in Besen Local over Bluetooth. Select the discovered charger and leave **LAN address (optional)** empty. For an existing Besen Local entry with a saved Bluetooth address, select **Reconfigure** > **Use Bluetooth**.

To move LAN control to Besen Local, disable every entry in the other integration that uses UDP **28376**. Restart Home Assistant to release the port, then set up LAN in Besen Local. Use one enabled entry per physical charger.

The charger protocol does not encrypt its UDP messages. Use a trusted local network and keep these ports off the public internet.

## Connection failures

During a LAN outage, Besen gives LAN time to reconnect first. If the charger has a saved Bluetooth address and is reachable through a local adapter or proxy, Besen releases LAN and switches to Bluetooth. It reconnects to LAN when it can verify fresh charger data there again. Entries added directly over LAN keep retrying LAN.

Entities can briefly become unavailable during the switch. Their identities and settings stay the same. Send a new command after the charger is reachable if a previous command failed.

The **Active connection** diagnostic sensor shows **Wi-Fi**, **Bluetooth**, or **Disconnected** on the device page. It stays readable while the entry is loaded, including when the charger's other entities are unavailable.

A network timeout does not request a new PIN. If the charger rejects its saved PIN, follow Home Assistant's reauthentication prompt and enter the current PIN. Home Assistant checks the new PIN over the selected transport first. If LAN is unavailable, it can verify the PIN over Bluetooth when the charger has a saved Bluetooth address.

If setup cannot be verified, check the charger address, Wi-Fi association, PIN and UDP routing. Confirm that no phone app or other client is holding the charger connection. The previous saved connection is kept when a reconfiguration check fails.
