# AMS AutoSpool – Installation Guide

See the [project README](../README.md) for an overview of NFC filament management and optional QR labels.

## 1. Prerequisites

The following components are required:

- Bambu Lab P2S
- AMS 2 Pro
- Bambu Studio on macOS
- Python 3
- Home Assistant
- Bambu Lab integration for Home Assistant
- Spoolman
- Home Assistant Companion App
- Compatible NFC tags for NFC identification, or printed Home Assistant QR codes for experimental QR identification

All components must be operational before installing AMS AutoSpool.

The reference installation uses Home Assistant Container and Bambu Lab integration version 2.4.1.

## 2. System preparation

Download the AMS AutoSpool repository from GitHub.

Ensure that:

- Home Assistant can communicate with the printer.
- Home Assistant can access the Spoolman REST API.
- The computer running Bambu Studio can access Home Assistant.
- The selected identification method can trigger Home Assistant `tag_scanned` events. Validate QR scanning before relying on it.

## 3. Configure Spoolman

Open the Spoolman settings and create the following additional fields.

### Spool fields

| Key | Type | Purpose |
|---|---|---|
| nfc_tag | Text | Unique Home Assistant tag identifier (NFC or QR) |

### Filament fields

| Key | Type | Purpose |
|---|---|---|
| bambu_filament_id | Text | Bambu Lab filament profile identifier |
| nozzle_min_temp | Integer | Minimum nozzle temperature |
| nozzle_max_temp | Integer | Maximum nozzle temperature |

### Example filament configuration

| Property | Example |
|---|---|
| Manufacturer | Eryone |
| Material | PLA |
| Color | 000000 |
| Diameter | 1.75 mm |
| Bambu filament ID | GFL99 |
| Minimum nozzle temperature | 190 |
| Maximum nozzle temperature | 240 |

The temperatures above are example values. Always use temperatures appropriate for the actual filament.

### Supported fallback profiles

| Profile | Material | Minimum | Maximum |
|---|---|---|---|
| GFL99 | Generic PLA | 190°C | 240°C |
| GFG99 | Generic PETG | 220°C | 270°C |

Other filament profiles require explicit minimum and maximum nozzle temperatures.

### Spool locations

AMS AutoSpool uses the following location names:

- Storage
- AMS Slot 1
- AMS Slot 2
- AMS Slot 3
- AMS Slot 4

These names must match the automation configuration exactly.

Only one non-archived spool may be assigned to each AMS slot.

## 4. Configure Home Assistant REST commands

Copy `homeassistant/rest.yaml` to the Home Assistant configuration directory.

Replace every occurrence of `YOUR_SPOOLMAN_IP` with the IP address or hostname of your Spoolman server.

If necessary, adjust the port number. The default configuration uses port 7912.

Add the following entry to `configuration.yaml`:

    rest_command: !include rest.yaml

If REST commands are already configured, merge the supplied commands into your existing configuration instead of creating a duplicate configuration entry.

## 5. Configure Home Assistant shell commands

Copy `homeassistant/shell.yaml` to the Home Assistant configuration directory.

Add the following entry to `configuration.yaml`:

    shell_command: !include shell.yaml

Merge the commands into your existing shell configuration if applicable.

Create the following directory inside the Home Assistant configuration directory:

    /config/bambu_prints

For a Docker installation with a container named `homeassistant`, use:

    docker exec homeassistant mkdir -p /config/bambu_prints

The directory must be writable by Home Assistant.

Python 3 must be available within the Home Assistant runtime environment.

Validate the Home Assistant configuration and restart Home Assistant.

## 6. Configure Home Assistant automations

The repository contains four automation files:

| File | Purpose |
|---|---|
| nfc_filament.yaml | NFC identification and AMS configuration |
| spool_removed.yaml | Automatic storage registration |
| receive_print_data.yaml | Receive slicer consumption data |
| print_consumption.yaml | Filament consumption accounting |

Create a new empty automation in Home Assistant for each file.

Open the YAML editor, replace the contents with the corresponding repository file, and save the automation.

### Entity configuration

Replace the example entity IDs with the corresponding entities from your own Bambu Lab integration.

| Example entity | Purpose |
|---|---|
| sensor.bambu_lab_ams_2_pro_tray_1 | AMS slot 1 |
| sensor.bambu_lab_ams_2_pro_tray_2 | AMS slot 2 |
| sensor.bambu_lab_ams_2_pro_tray_3 | AMS slot 3 |
| sensor.bambu_lab_ams_2_pro_tray_4 | AMS slot 4 |
| sensor.bambu_lab_p2s_printstatus | Print status |
| sensor.bambu_lab_p2s_printvoortgang | Print progress |
| sensor.bambu_lab_p2s_taaknaam | Print task name |

Entity IDs depend on the installation and configured language.

The AMS tray entities must provide the `empty` and `slot` attributes.

The print task entity must provide the `ams_mapping` attribute.

The reference implementation uses AMS index 0 and zero-based tray indexes in the AMS mapping.

Print progress must be represented as a percentage between 0 and 100.

## 7. Install the Python watcher

Copy `scripts/bambu_spoolman.py` to your macOS home directory.

The expected location is:

    ~/bambu_spoolman.py

Open the script and configure:

    HA_URL = "https://YOUR_HOME_ASSISTANT_IP:8123"
    WEBHOOK_ID = "bambu_spoolman_data"
    VERIFY_SSL = True

Replace the Home Assistant URL with your actual URL.

The webhook ID must match the webhook automation in Home Assistant.

Keep SSL verification enabled when using a trusted HTTPS certificate.

For installations using a self-signed certificate, configuring certificate trust is recommended. Disabling SSL verification is supported but reduces connection security.

### Start the watcher manually

Open Terminal and execute:

    /usr/bin/python3 ~/bambu_spoolman.py

The watcher should display its monitoring directory and the number of known fingerprints.

Stop the manual process with Ctrl+C before configuring automatic startup.

## 8. Configure automatic macOS startup

Copy the supplied file:

    macos/nl.bambu.spoolman.plist

To:

    ~/Library/LaunchAgents/nl.bambu.spoolman.plist

Create the LaunchAgents directory if necessary:

    mkdir -p ~/Library/LaunchAgents

Edit the plist file and replace every occurrence of `YOUR_USERNAME` with your macOS username.

Verify that the Python executable and script paths are correct.

Validate the plist:

    plutil -lint ~/Library/LaunchAgents/nl.bambu.spoolman.plist

Load the LaunchAgent:

    launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/nl.bambu.spoolman.plist

Check its status:

    launchctl list | grep nl.bambu.spoolman

The watcher will start automatically when the user logs in.

### Restart the watcher

After modifying the Python script, execute:

    launchctl kickstart -k gui/$(id -u)/nl.bambu.spoolman

### Log files

Standard output:

    ~/bambu_spoolman.log

Standard errors:

    ~/bambu_spoolman_error.log

Persistent fingerprint history:

    ~/.bambu_spoolman_sent.json

The fingerprint history file is created after the first successful submission.

## 9. Register spool identifiers

### NFC identification

Attach a compatible NFC tag to each filament spool.

Register the tag using Home Assistant and copy its tag ID into the corresponding Spoolman spool's `nfc_tag` field.

Each spool must have a unique Home Assistant tag identifier.

Ensure that the spool is associated with a correctly configured filament profile in Spoolman.

Not all manufacturer RFID or NFC tags support automatic scanning through the Home Assistant Companion App.

### Optional: QR code label generator

QR identification is an experimental alternative to NFC. The generator uses the existing `nfc_tag` spool field; no additional field or automation is intended to be required.

Create a unique tag in Home Assistant for each QR-identified spool and enter its tag ID in the corresponding Spoolman `nfc_tag` field. An existing NFC tag ID can also be reused for the same spool. Store only the ID, not the complete URL.

The generator encodes the following URL:

```text
https://www.home-assistant.io/tag/<tag_id>
```

Manufacturer QR codes that link to product websites are not directly compatible with this workflow.

#### Install the label generator

The supplied `scripts/spoolman_label.py` is designed for macOS with a configured CUPS printer queue. It supports the DYMO LabelWriter 400 reference setup.

Install the dependencies using the same Python interpreter that will run the script:

```bash
python3 -m pip install --user "qrcode[pil]" reportlab==4.4.0
```

Open `scripts/spoolman_label.py` and configure:

```python
SPOOLMAN = "http://YOUR_SPOOLMAN_IP:7912"
PRINTER = "YOUR_DYMO_PRINTER_NAME"
```

Find the printer queue name and its supported media options:

```bash
lpstat -p
lpoptions -p YOUR_DYMO_PRINTER_NAME -l
```

The supplied script uses these media settings:

| DYMO label | PDF dimensions (mm) | CUPS PageSize | QR size (mm) |
|---|---|---|---|
| 99012 | 88.9 × 36 | `w102h252` | 30 × 30 |
| 99017 | 50.8 × 12.7 | `w36h144` | 11 × 11 |

The 99017 dimensions correspond to the reference printer driver's 36 × 144 point page size. QR dimensions include the white border. Verify that your printer queue supports the listed media codes before printing. Load the matching physical label roll.

#### Generate and print a label

From the repository root, run:

```bash
python3 scripts/spoolman_label.py 6
```

Replace `6` with the desired Spoolman spool ID. The script retrieves the filament details and registered tag ID from Spoolman.

Select the label format, then choose a full filament label or QR code only. Finally, select Preview, Print directly, or Cancel. Preview opens the PDF in macOS and asks for print confirmation in Terminal. Direct printing submits one label without an additional confirmation.

#### Validate QR identification

Scan the generated QR code with the phone camera and open the Home Assistant tag link. Verify that Home Assistant receives a `tag_scanned` event containing the registered tag ID (Developer Tools > Events).

The existing automation is intended to handle this event in the same way as an NFC scan. Verify the complete spool assignment workflow before relying on QR identification. Physical print quality, small-label scan reliability and end-to-end QR assignment have not yet been fully validated.

## 10. First spool registration

1. Ensure that an AMS slot is empty.
2. Scan the NFC tag attached to the filament spool, or scan its Home Assistant QR code and open the tag link (experimental).
3. Insert the spool into the empty AMS slot within 60 seconds.
4. Verify the material, color and temperature configuration.
5. Verify the corresponding spool location in Spoolman.

If no spool insertion is detected within 60 seconds, the spool location is set to Storage.

Only one tag registration can be processed at a time.

## 11. First print

Prepare a small single-plate print in Bambu Studio.

Ensure that all required filament spools are registered in their correct AMS slots.

Send the print directly from Bambu Studio to the printer.

When the printer starts running, AMS AutoSpool retrieves the latest received slicer data and matches the filament IDs to the AMS slots and Spoolman spool IDs.

During printing, the automation stores the print progress.

After successful completion, the estimated filament consumption is deducted from the corresponding Spoolman inventory.

Verify that the recorded consumption matches the slicer estimates.

## 12. Important limitations

- The reference implementation supports one AMS with four slots.
- External spool consumption is not currently supported.
- QR identification is experimental; printer media options may differ by driver, and small QR codes require scan validation.
- Prints started directly on the printer without fresh metadata from the monitored Bambu Studio instance are not reliably supported. Accounting may be skipped or stale metadata may be used. Start prints from Bambu Studio.
- The most recently received slicer file is used. There is no guaranteed unique association between that file and the actual print job.
- Avoid slicing unrelated projects immediately before starting a previously sliced print.
- Multi-plate projects have not been validated. The watcher collects filament data from all plates contained in the metadata.
- Filament consumption is based on slicer estimates, not physical measurements.
- Failed print consumption is estimated proportionally using print progress.
- Cancelled print accounting has not been fully validated.
- Recovery after a Home Assistant restart requires previously persisted accounting targets.
- Do not manually modify affected spool weights while an accounting operation is pending.
- Older unused print data files may remain on disk.
- A crash between webhook submission and fingerprint persistence may result in repeated submissions.
- A successful webhook HTTP response does not guarantee that the JSON file was written successfully.

## 13. Security considerations

The webhook accepts local POST requests and does not require a Home Assistant access token. Use a unique webhook identifier and configure the same identifier in the watcher and the webhook automation.

Keep Home Assistant and Spoolman protected from unauthorized network access. Do not expose the webhook publicly.

Keep HTTPS certificate verification enabled whenever possible. Submitted metadata contains local filesystem paths; remove sensitive information before sharing logs or diagnostic data.

## 14. Validation status

The core workflows have been demonstrated on the reference installation. The published configuration has not yet been validated through an independent clean installation.

Duplicate suppression after watcher restart, failed and cancelled print accounting, interrupted accounting recovery, and end-to-end QR identification require further validation. The QR label generator has not been independently validated on a clean installation.

For technical details, see the [System Architecture](architecture.md). For diagnostics, see the [Troubleshooting Guide](troubleshooting.md).

## Optional Java Label Manager

The graphical Java Swing alternative to the Python label generator requires Java 8 or newer and a configured CUPS printer queue. The macOS app and JAR were tested by the maintainer on macOS 12.6 with Java 8. [Standalone JAR](https://github.com/Domotixz/AMS-AutoSpool/releases/download/v0.3.0-beta/AMS-AutoSpool-Java8-public.jar) · [macOS ZIP](https://github.com/Domotixz/AMS-AutoSpool/releases/download/v0.3.0-beta/AMS-AutoSpool-Java8-macOS-public.zip) · [Release page](https://github.com/Domotixz/AMS-AutoSpool/releases/tag/v0.3.0-beta).

Extract the macOS ZIP and open the app in Finder, or run the standalone JAR with `java -jar AMS-AutoSpool-Java8-public.jar`. The app is unsigned and does not bundle Java. Enter your Spoolman URL and CUPS printer queue name, refresh the spool list, select a spool with a registered `nfc_tag`, choose the label format and content, then select preview or print. The application remembers the server and printer settings. Preview opens the PDF in the system viewer. Printing uses `lp` and the media codes documented above. The GUI is currently in Dutch. No Python dependencies are required for this label tool; the existing Bambu Studio watcher still requires Python. No Home Assistant automation changes are required for label generation. End-to-end QR assignment remains experimental; other operating systems and printer drivers have not been validated.

## Optional AMS spool dashboard

See the [AMS dashboard setup](ams-dashboard.md) to display the assigned spools and remaining filament in Home Assistant.
