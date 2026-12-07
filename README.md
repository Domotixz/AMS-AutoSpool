# AMS AutoSpool

AMS AutoSpool uses NFC tags to manage individual filament spools in Spoolman and configure Bambu Lab AMS slots through Home Assistant.

## Manage filament with NFC

1. Register a Home Assistant NFC tag and link its ID to the spool in Spoolman.
2. Scan the tag, then insert the spool into an empty AMS slot within 60 seconds.
3. Home Assistant retrieves the spool's filament profile, configures the AMS slot with its material, color and nozzle temperature range, and records the spool's location in Spoolman.

Each spool has its own record, so you can track two rolls of the same filament separately. The setup also uses Bambu Studio slicer estimates to deduct filament consumption from the corresponding Spoolman records after a completed print.

## Installation

Follow the [installation guide](docs/installation.md) to set up Home Assistant, Spoolman, and Bambu Studio. The reference setup uses a Bambu Lab P2S with an AMS 2 Pro.

## Optional AMS spool dashboard

See the [AMS dashboard setup](docs/ams-dashboard.md) to display the assigned spools and remaining filament in Home Assistant.

## Optional QR codes

If you want to scan spools without NFC tags, the included label generator can print a Home Assistant QR code for each spool using its registered tag ID in Spoolman. Scan the label with your phone camera and open the Home Assistant tag link. Manufacturer QR codes that open a product page require a separate Home Assistant QR label for this workflow.

The macOS label generator supports the DYMO LabelWriter 400 with 99012 and 99017 labels. It can generate full filament labels or QR-only labels, with preview or direct printing. See the [QR setup instructions](docs/installation.md#optional-qr-code-label-generator) for dependencies and usage.

QR spool assignment is experimental and still requires end-to-end validation.

## Optional graphical Label Manager (Java)

The Java Swing Label Manager provides a single window for selecting a tagged spool from Spoolman, choosing DYMO 99012 or 99017, selecting a full label or QR-only label, and previewing or printing it. Java 8 or newer is required; Python is not required for this label tool. The macOS app and JAR were tested by the maintainer on macOS 12.6 with Java 8. Printing uses CUPS, so Windows printing is not supported by this implementation. See the [Java Label Manager instructions](docs/installation.md#optional-java-label-manager). [Download the Java Label Manager (v0.3.0-beta)](https://github.com/Domotixz/AMS-AutoSpool/releases/tag/v0.3.0-beta).
