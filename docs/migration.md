# Switch to Besen Local

Besen Local 1.0.0 uses the Home Assistant domain `besen_local` and requires Home Assistant 2026.11.0 or later. Home Assistant creates a new entry when you set up the charger in Besen Local.

## Before you switch

Make a Home Assistant backup. Record the charger name, its LAN address if you use LAN, and the entity IDs your automations and dashboards use. Have the charger's six-digit PIN handy.

Marketplace can uninstall the old custom Besen package only after all its Besen entries are removed, including disabled entries. You can test Besen Local alongside the installed package first while keeping the old entries for rollback.

## Test beside an existing setup

1. Download a Besen Local release. Copy its `custom_components/besen_local` folder to `/config/custom_components/besen_local` in Home Assistant.
2. Disable the old Besen entry for this charger under **Settings** > **Devices & services**. To test LAN, also disable every old Besen entry configured for LAN, including entries currently using Bluetooth fallback. Both packages use UDP port 28376. Restart Home Assistant.
3. Set up the charger in Besen Local using the steps below. Keep one enabled entry per charger.
4. Check the new entity values and **Active connection** before deciding whether to switch permanently. To go back, disable the Besen Local entry and re-enable the previous Besen entries.

## Install through Marketplace

1. Disable the existing Besen entries for the chargers you are moving.
2. For a previous Marketplace installation, remove all the old Besen entries after verifying your backup, then uninstall the old package. For a previous manual installation, disable all its Besen entries before moving the old `besen` folder out of `custom_components`. For the built-in integration, keep the entries for the chargers you are moving disabled.
3. Open the [Besen Local repository in Marketplace][marketplace] and install the release. Restart Home Assistant after changing an installed package.
4. Set up the charger in Besen Local if you have not already added it during testing.
5. Update automations, scripts, and dashboards to use the new entities. Change any `besen.start_charging` actions to `besen_local.start_charging`. Check device-based triggers and Energy dashboard settings as well.

Home Assistant may add a suffix to the new entity IDs while it retains the old ones. After you remove the old entry, you can rename new entities to reuse the original IDs. Check the automations that refer to those IDs.

## Add the charger

Open **Settings** > **Devices & services** > **Add integration** > **Besen Local**. For automatic Bluetooth fallback, add the charger through Bluetooth first. If it is already on Wi-Fi, open **Reconfigure** > **Use LAN** and enter the existing address and PIN. You can also add the charger directly over LAN for LAN-only use.

Confirm that the device page shows fresh values and the expected **Active connection**.

## Reinstall the old version

If you removed the old installations or entries, you can restore your Home Assistant backup. [Besen v0.7.1][previous] remains available for the old custom domain.

[marketplace]: https://my.home-assistant.io/redirect/marketplace_repository/?owner=moryoav&repository=besen&category=integration
[previous]: https://github.com/moryoav/besen/releases/tag/v0.7.1
