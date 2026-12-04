# AMS AutoSpool

Automated NFC-based filament management and consumption tracking for Bambu Lab, Home Assistant and Spoolman.

## Overview

AMS AutoSpool connects Bambu Lab printers, Home Assistant and Spoolman to automate filament identification, AMS configuration, inventory management and filament consumption tracking.

Simply scan the NFC tag attached to a filament spool and insert the spool into an available AMS slot.

## Features

- NFC-based filament identification.
- Support for third-party filament brands.
- Automatic AMS slot detection.
- Automatic filament profile, color and nozzle temperature configuration.
- Automatic spool location tracking in Spoolman.
- Automatic filament consumption tracking.
- Multi-color print support.
- Persistent fingerprint storage to prevent repeated file submissions.
- Automatic background operation on macOS.
- No printer firmware modifications required.

## Architecture

| Component | Purpose |
|---|---|
| Bambu Lab P2S | 3D printing |
| AMS 2 Pro | Filament handling |
| Bambu Studio | Slicing and print preparation |
| Python watcher | Extracting filament consumption from 3MF files |
| Home Assistant | Automation and coordination |
| Spoolman | Filament inventory management |
| NFC tags | Unique spool identification |

## Tested environment

- Bambu Lab P2S
- AMS 2 Pro
- Bambu Studio on macOS
- Home Assistant Container
- Bambu Lab Home Assistant integration
- Spoolman
- iPhone with Home Assistant Companion App

Compatibility with other printers and operating systems has not yet been verified.

## Project status

**Early beta – v0.1.0**

| Functionality | Status |
|---|---|
| NFC spool identification | Tested |
| Automatic AMS configuration | Tested |
| Spool location tracking | Tested |
| NFC timeout handling | Tested |
| Filament consumption extraction | Tested |
| Multi-color consumption tracking | Tested |
| Automatic Python startup | Tested |
| Persistent fingerprint storage | Storage verified |
| Duplicate prevention after restart | Pending validation |
| Cancelled print accounting | Pending validation |
| Interrupted accounting recovery | Pending validation |
| Home Assistant dashboard | Under development |

## Known limitations

- The Python watcher currently runs on the computer running Bambu Studio.
- Print data selection is based on the most recently received print file.
- Consumption tracking uses slicer estimates rather than physical weight measurements.
- Consumption for cancelled prints is estimated using print progress.
- Duplicate submissions remain possible if the watcher crashes between sending data and saving its fingerprint.
- The system relies on correct NFC-based spool registration.

## Installation

Installation instructions and configuration files are currently being prepared.

## Roadmap

- Complete installation documentation.
- Validate restart and recovery scenarios.
- Create a dedicated Home Assistant dashboard.
- Investigate support for additional operating systems and printers.
- Evaluate packaging as a Home Assistant custom integration.

## Disclaimer

AMS AutoSpool is an independent community project and is not affiliated with Bambu Lab, Home Assistant or Spoolman.

## License

MIT License.
