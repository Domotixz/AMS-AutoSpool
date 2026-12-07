# Optional AMS spool dashboard

The card shows four spool drawings with their filament colors, names, brands, materials, remaining weights and fill percentages. It reads Spoolman through the existing `rest_command.spoolman_get_spools` action. It matches non-archived spools by their `AMS Slot 1` through `AMS Slot 4` locations. Card status labels and weight formatting are in Dutch.

## Install

1. Set up the AMS AutoSpool REST commands and slot locations using the [installation guide](installation.md).
2. Add the [dashboard template sensor](../homeassistant/dashboard/ams-autospool-sensor.yaml) to your Home Assistant configuration. If `template:` already exists, merge the list item into it. If you use `template: !include template.yaml`, copy the list item into that file, without the outer `template:` key, and align its indentation with the other list items.
3. Validate the Home Assistant configuration and restart to load the sensor. In **Developer tools → States**, verify that `sensor.ams_autospool_slots` has four entries under `slots`.
4. Copy [ams-spoelen-kaart.js](../homeassistant/dashboard/ams-spoelen-kaart.js) to the `www` directory under your Home Assistant configuration directory. Add `/local/ams-spoelen-kaart.js` as a **JavaScript module** in **Settings → Dashboards → Resources**. If you just created the `www` directory, restart Home Assistant to make it available.
5. Add a **Manual** card to an existing dashboard and paste [card.yaml](../homeassistant/dashboard/card.yaml). If the sensor has a different entity ID, update the card's `entity` field.

Spool assignments and remaining weights refresh once per minute. A hollow spool means Spoolman has no roll assigned to that slot. It does not report whether a roll is physically present. If multiple non-archived rolls have the same slot location, the card displays a conflict. For a registered roll without a known starting weight, the card shows the remaining grams when available and omits the percentage.
