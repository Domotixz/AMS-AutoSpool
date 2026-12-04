AMS-AutoSpool-main.zipBestand
Nagedacht gedurende 23s
Eindcontrole AMS AutoSpool

Ik heb het daadwerkelijke ZIP-bestand uit GitHub geopend. Er zijn 14 bestanden aanwezig, inclusief de MIT-licentie, broncode en documentatie.

Ik heb helaas al twee concrete fouten gevonden die we vóór publicatie moeten herstellen.

    README.md: de tekst is afgebroken bij “Scan the NFC tag”. Een groot gedeelte van de README ontbreekt.

    LaunchAgent: het plist-bestand wordt door de XML/plist-parser afgekeurd.

De zes YAML-bestanden zijn allemaal succesvol door de YAML-parser gekomen.

Bij verdere controle blijken ook twee andere documentatiebestanden afgebroken.

Bestand
	

Resultaat

README.md
	

Onvolledig

LICENSE
	

Correct

CHANGELOG.md
	

Volledig

architecture.md
	

Volledig

installation.md
	

Onvolledig

troubleshooting.md
	

Onvolledig

nfc_filament.yaml
	

Geldige YAML

spool_removed.yaml
	

Geldige YAML

receive_print_data.yaml
	

Geldige YAML

print_consumption.yaml
	

Geldige YAML

rest.yaml
	

Geldige YAML

shell.yaml
	

Geldige YAML

bambu_spoolman.py
	

Geldige Python-syntax

nl.bambu.spoolman.plist
	

XML-fout
Privacycontrole

Ik heb geen hardcoded IP-adressen, wachtwoorden of persoonlijke gebruikerspaden aangetroffen. De placeholders zijn aanwezig.
Eerste correctie

De oorzaak van de plist-fout is bewezen: er staat een lege regel vóór de XML-declaratie. Na het verwijderen daarvan accepteert de parser het volledige bestand.

Open in GitHub:

macos/nl.bambu.spoolman.plist

Verwijder uitsluitend de eerste lege regel. Het bestand moet direct beginnen met:

<?xml version="1.0" encoding="UTF-8"?>

Commit message:
Fix invalid XML declaration in LaunchAgent

Daarna herstellen we de drie afgebroken documentatiebestanden. Die zal ik als complete downloadbare bestanden aanleveren, zodat we niet opnieuw tegen afgebroken teksten aanlopen.

Publicatiestatus: nog niet gereed. De syntaxcontroles zijn uitgevoerd, maar vormen geen volledige functionele test van de publicatieversie.
done
Nagedacht gedurende 24s

Stap 17: README.md herstellen.

Ik heb de volledige README opnieuw samengesteld en alle interne bestandsverwijzingen gecontroleerd.

Download README.md⁠
Compleet Markdown-bestand

Vervang hiermee de bestaande README.md in GitHub.

Commit message:
Restore complete README documentation

Alle interne bestandsverwijzingen komen overeen met de bestanden in jouw ZIP. De externe links zijn niet live gecontroleerd.

Resterende correcties:

    installation.md

    troubleshooting.md

Daarna volgt de definitieve publicatiecontrole.
README.mdDocument
ik heb de readme aangepast danwel vervangen

Stap 18: installation.md herstellen.

Het volgende bestand dat we moeten vervangen is docs/installation.md. De README is volgens jouw bevestiging inmiddels vervangen.

Download de volledige installation.md⁠

Vervang hiermee het bestaande bestand docs/installation.md in GitHub.

Commit message:
Restore complete installation documentation

Ik heb de bestaande installatiehandleiding uit jouw ZIP-bestand behouden en het afgebroken gedeelte aangevuld, inclusief de beveiligingsaspecten en de resterende validatietests.

Er resteert hierna nog één documentatiecorrectie: troubleshooting.md.
installation.mdDocument
AMS AutoSpool – Installation Guide
1. Prerequisites

The following components are required:

    Bambu Lab P2S
    AMS 2 Pro
    Bambu Studio on macOS
    Python 3
    Home Assistant
    Bambu Lab integration for Home Assistant
    Spoolman
    Home Assistant Companion App
    Compatible NFC tags

All components must be operational before installing AMS AutoSpool.

The reference installation uses Home Assistant Container and Bambu Lab integration version 2.4.1.
2. System preparation

Download the AMS AutoSpool repository from GitHub.

Ensure that:

    Home Assistant can communicate with the printer.
    Home Assistant can access the Spoolman REST API.
    The computer running Bambu Studio can access Home Assistant.
    NFC tags can trigger Home Assistant tag_scanned events.

3. Configure Spoolman

Open the Spoolman settings and create the following additional fields.
Spool fields
Key	Type	Purpose
nfc_tag	Text	Unique NFC tag identifier
Filament fields
Key	Type	Purpose
bambu_filament_id	Text	Bambu Lab filament profile identifier
nozzle_min_temp	Integer	Minimum nozzle temperature
nozzle_max_temp	Integer	Maximum nozzle temperature
Example filament configuration
Property	Example
Manufacturer	Eryone
Material	PLA
Color	000000
Diameter	1.75 mm
Bambu filament ID	GFL99
Minimum nozzle temperature	190
Maximum nozzle temperature	240

The temperatures above are example values. Always use temperatures appropriate for the actual filament.
Supported fallback profiles
Profile	Material	Minimum	Maximum
GFL99	Generic PLA	190°C	240°C
GFG99	Generic PETG	220°C	270°C

Other filament profiles require explicit minimum and maximum nozzle temperatures.
Spool locations

AMS AutoSpool uses the following location names:

    Storage
    AMS Slot 1
    AMS Slot 2
    AMS Slot 3
    AMS Slot 4

These names must match the automation configuration exactly.

Only one non-archived spool may be assigned to each AMS slot.
4. Configure Home Assistant REST commands

Copy homeassistant/rest.yaml to the Home Assistant configuration directory.

Replace every occurrence of YOUR_SPOOLMAN_IP with the IP address or hostname of your Spoolman server.

If necessary, adjust the port number. The default configuration uses port 7912.

Add the following entry to configuration.yaml:
rest_command: !include rest.yaml

If REST commands are already configured, merge the supplied commands into your existing configuration instead of creating a duplicate configuration entry.
5. Configure Home Assistant shell commands

Copy homeassistant/shell.yaml to the Home Assistant configuration directory.

Add the following entry to configuration.yaml:
shell_command: !include shell.yaml

Merge the commands into your existing shell configuration if applicable.

Create the following directory inside the Home Assistant configuration directory:
/config/bambu_prints

For a Docker installation with a container named homeassistant, use:
docker exec homeassistant mkdir -p /config/bambu_prints

The directory must be writable by Home Assistant.

Python 3 must be available within the Home Assistant runtime environment.

Validate the Home Assistant configuration and restart Home Assistant.
6. Configure Home Assistant automations

The repository contains four automation files:
File	Purpose
nfc_filament.yaml	NFC identification and AMS configuration
spool_removed.yaml	Automatic storage registration
receive_print_data.yaml	Receive slicer consumption data
print_consumption.yaml	Filament consumption accounting

Create a new empty automation in Home Assistant for each file.

Open the YAML editor, replace the contents with the corresponding repository file, and save the automation.
Entity configuration

Replace the example entity IDs with the corresponding entities from your own Bambu Lab integration.
Example entity	Purpose
sensor.bambu_lab_ams_2_pro_tray_1	AMS slot 1
sensor.bambu_lab_ams_2_pro_tray_2	AMS slot 2
sensor.bambu_lab_ams_2_pro_tray_3	AMS slot 3
sensor.bambu_lab_ams_2_pro_tray_4	AMS slot 4
sensor.bambu_lab_p2s_printstatus	Print status
sensor.bambu_lab_p2s_printvoortgang	Print progress
sensor.bambu_lab_p2s_taaknaam	Print task name

Entity IDs depend on the installation and configured language.

The AMS tray entities must provide the empty and slot attributes.

The print task entity must provide the ams_mapping attribute.

The reference implementation uses AMS index 0 and zero-based tray indexes in the AMS mapping.

Print progress must be represented as a percentage between 0 and 100.
7. Install the Python watcher

Copy scripts/bambu_spoolman.py to your macOS home directory.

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
Start the watcher manually

Open Terminal and execute:
/usr/bin/python3 ~/bambu_spoolman.py

The watcher should display its monitoring directory and the number of known fingerprints.

Stop the manual process with Ctrl+C before configuring automatic startup.
8. Configure automatic macOS startup

Copy the supplied file:
macos/nl.bambu.spoolman.plist

To:
~/Library/LaunchAgents/nl.bambu.spoolman.plist

Create the LaunchAgents directory if necessary:
mkdir -p ~/Library/LaunchAgents

Edit the plist file and replace every occurrence of YOUR_USERNAME with your macOS username.

Verify that the Python executable and script paths are correct.

Validate the plist:
plutil -lint ~/Library/LaunchAgents/nl.bambu.spoolman.plist

Load the LaunchAgent:
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/nl.bambu.spoolman.plist

Check its status:
launchctl list | grep nl.bambu.spoolman

The watcher will start automatically when the user logs in.
Restart the watcher

After modifying the Python script, execute:
launchctl kickstart -k gui/$(id -u)/nl.bambu.spoolman
Log files

Standard output:
~/bambu_spoolman.log

Standard errors:
~/bambu_spoolman_error.log

Persistent fingerprint history:
~/.bambu_spoolman_sent.json

The fingerprint history file is created after the first successful submission.
9. Register NFC tags

Attach a compatible NFC tag to each filament spool.

Register the tag using Home Assistant and copy its tag ID into the corresponding Spoolman spool's nfc_tag field.

Each spool must have a unique NFC tag identifier.

Ensure that the spool is associated with a correctly configured filament profile in Spoolman.

Not all manufacturer RFID or NFC tags support automatic scanning through the Home Assistant Companion App.
10. First spool registration

    Ensure that an AMS slot is empty.
    Scan the NFC tag attached to the filament spool.
    Insert the spool into the empty AMS slot within 60 seconds.
    Verify the material, color and temperature configuration.
    Verify the corresponding spool location in Spoolman.

If no spool insertion is detected within 60 seconds, the spool location is set to Storage.

Only one NFC registration can be processed at a time.
11. First print

Prepare a small single-plate print in Bambu Studio.

Ensure that all required filament spools are registered in their correct AMS slots.

Send the print directly from Bambu Studio to the printer.

When the printer starts running, AMS AutoSpool retrieves the latest received slicer data and matches the filament IDs to the AMS slots and Spoolman spool IDs.

During printing, the automation stores the print progress.

After successful completion, the estimated filament consumption is deducted from the corresponding Spoolman inventory.

Verify that the recorded consumption matches the slicer estimates.
12. Important limitations

    The reference implementation supports one AMS with four slots.
    External spool consumption is not currently supported.
    The most recently received slicer file is used. There is no guaranteed unique association between that file and the actual print job.
    Avoid slicing unrelated projects immediately before starting a previously sliced print.
    Multi-plate projects have not been validated. The watcher collects filament data from all plates contained in the metadata.
    Filament consumption is based on slicer estimates, not physical measurements.
    Failed print consumption is estimated proportionally using print progress.
    Cancelled print accounting has not been fully validated.
    Recovery after a Home Assistant restart requires previously persisted accounting targets.
    Do not manually modify affected spool weights while an accounting operation is pending.
    Older unused print data files may remain on disk.
    A crash between webhook submission and fingerprint persistence may result in repeated submissions.
    A successful webhook HTTP response does not guarantee that the JSON file was written successfully.

13. Security considerations

The webhook accepts local POST requests and does not require a Home Assistant access token. Use a unique webhook identifier and configure the same identifier in the watcher and the webhook automation.

Keep Home Assistant and Spoolman protected from unauthorized network access. Do not expose the webhook publicly.

Keep HTTPS certificate verification enabled whenever possible. Submitted metadata contains local filesystem paths; remove sensitive information before sharing logs or diagnostic data.
14. Validation status

The core workflows have been demonstrated on the reference installation. The published configuration has not yet been validated through an independent clean installation.

Duplicate suppression after watcher restart, failed and cancelled print accounting, and interrupted accounting recovery require further validation.

For technical details, see the
System Architecture. For diagnostics, see the
Troubleshooting Guide.


