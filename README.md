# AMS AutoSpool

**Automated NFC-based filament management and consumption tracking for Bambu Lab, Home Assistant and Spoolman.**

![Version](https://img.shields.io/badge/version-0.1.0--beta-orange)
![License](https://img.shields.io/badge/license-MIT-blue)
![Platform](https://img.shields.io/badge/platform-macOS-lightgrey)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-compatible-41BDF5)
![Status](https://img.shields.io/badge/status-early%20beta-orange)

## Overview

AMS AutoSpool brings automated filament identification, AMS configuration, inventory management and consumption tracking together in a single system.

Scan your filament spool, insert it into an available AMS slot and start printing.

No manual AMS slot selection. No manual consumption calculations. No dependency on original Bambu Lab filament spools.

## Key features

- NFC-based filament identification.
- Automatic AMS slot detection.
- Support for third-party filament manufacturers.
- Automatic filament profile and color configuration.
- Automatic nozzle temperature configuration.
- Automatic spool location tracking.
- Automatic filament consumption accounting.
- Multi-color print support.
- Persistent print state and fingerprint history.
- Recovery mechanism for interrupted accounting.
- Automatic background operation on macOS.
- No printer firmware modifications.
- No additional dedicated server required when using an existing Home Assistant and Spoolman installation.

## System architecture

```mermaid
flowchart TD
    NFC["NFC-tagged filament spool"]
    APP["Home Assistant Companion App"]
    HA["Home Assistant"]
    AMS["Bambu Lab P2S + AMS 2 Pro"]
    STUDIO["Bambu Studio"]
    PY["Python watcher"]
    FILES["Persistent JSON storage"]
    SM["Spoolman"]

    NFC --> APP
    APP -->|Tag event| HA
    HA <-->|Bambu Lab integration| AMS
    STUDIO -->|Temporary 3MF files| PY
    STUDIO -->|Print job| AMS
    PY -->|HTTP webhook| HA
    HA <-->|Read and write| FILES
    HA <-->|REST API| SM
```

## How it works

### 1. Register your filament

Create a filament and spool in Spoolman and associate the spool with a Home Assistant NFC tag.

### 2. Scan and insert

Scan the NFC tag and insert the spool into an available AMS slot within 60 seconds.

Home Assistant detects the occupied slot, configures the filament profile, material, color and nozzle temperature range, and updates the Spoolman location.

### 3. Slice and print

The Python watcher extracts estimated filament consumption from temporary Bambu Studio 3MF files and sends it to Home Assistant. When printing starts, Home Assistant maps slicer filament IDs to AMS slots and registered Spoolman spools.

### 4. Automatic consumption accounting

After successful completion, estimated consumption is recorded in Spoolman. For prints reporting the failed state, consumption is estimated from the last recorded progress.

### 5. Remove the spool

Removing a spool from the AMS automatically changes its Spoolman location to Storage when exactly one matching spool is registered.

## Tested environment

| Component | Reference configuration |
|---|---|
| Printer | Bambu Lab P2S |
| Filament system | AMS 2 Pro |
| Slicer | Bambu Studio 02.09.02.62 |
| Operating system | macOS |
| Automation platform | Home Assistant Container |
| Printer integration | Bambu Lab integration 2.4.1 |
| Inventory | Spoolman |
| NFC scanning | iPhone and Home Assistant Companion App |
| Watcher | Python 3 |

Other hardware and operating systems have not been validated.

## Getting started

Follow the [Installation Guide](docs/installation.md). An existing working Home Assistant, Bambu Lab integration and Spoolman environment is required.

## Documentation

| Document | Description |
|---|---|
| [Installation Guide](docs/installation.md) | Installation and configuration |
| [System Architecture](docs/architecture.md) | Technical design and data flows |
| [Troubleshooting Guide](docs/troubleshooting.md) | Diagnostics and known issues |
| [Changelog](CHANGELOG.md) | Version history and roadmap |

## Repository structure

```text
AMS-AutoSpool/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── docs/
│   ├── installation.md
│   ├── architecture.md
│   └── troubleshooting.md
├── homeassistant/
│   ├── rest.yaml
│   ├── shell.yaml
│   └── automations/
│       ├── nfc_filament.yaml
│       ├── spool_removed.yaml
│       ├── receive_print_data.yaml
│       └── print_consumption.yaml
├── scripts/
│   └── bambu_spoolman.py
└── macos/
    └── nl.bambu.spoolman.plist
```

## Source code

| Component | File |
|---|---|
| Python watcher | [bambu_spoolman.py](scripts/bambu_spoolman.py) |
| macOS automatic startup | [LaunchAgent](macos/nl.bambu.spoolman.plist) |
| Spoolman REST commands | [rest.yaml](homeassistant/rest.yaml) |
| Persistent storage commands | [shell.yaml](homeassistant/shell.yaml) |
| NFC registration | [nfc_filament.yaml](homeassistant/automations/nfc_filament.yaml) |
| Spool removal | [spool_removed.yaml](homeassistant/automations/spool_removed.yaml) |
| Webhook reception | [receive_print_data.yaml](homeassistant/automations/receive_print_data.yaml) |
| Consumption accounting | [print_consumption.yaml](homeassistant/automations/print_consumption.yaml) |

## Project status

**Early beta – v0.1.0-beta**

| Functionality | Status |
|---|---|
| NFC spool identification | Verified on reference installation |
| Automatic AMS slot detection and configuration | Verified |
| Spool location management and NFC timeout | Verified |
| Filament metadata extraction | Verified |
| Successful multi-color accounting | Verified |
| Automatic Python watcher startup | Verified |
| Persistent fingerprint storage | Verified |
| Duplicate suppression after restart | Pending validation |
| Failed and cancelled print accounting | Pending validation |
| Interrupted accounting recovery | Pending validation |
| Independent installation testing | Pending validation |
| Dedicated Home Assistant dashboard | Planned |

## Known limitations

- One AMS unit with four slots; external spool accounting is unsupported.
- The watcher currently targets macOS.
- Latest received slicer data is selected without guaranteed unique print job correlation.
- Multi-plate projects have not been validated.
- Consumption is estimated, not physically measured.
- Failed print consumption is estimated proportionally per filament.
- Cancellation handling depends on the printer reporting the failed state.
- Interrupted accounting recovery requires previously persisted accounting targets; do not modify affected spool weights while accounting is pending.
- Older unused metadata may remain on disk.
- Duplicate submissions are possible under certain interruption scenarios.
- A successful webhook response does not guarantee filesystem storage.
- Correct NFC registration and spool-to-slot assignments are essential.

See the [System Architecture](docs/architecture.md) for details.

## Security

- Designed for local network operation.
- HTTPS certificate verification is enabled by default in the published watcher.
- Home Assistant webhooks are restricted to local requests.
- Customize the webhook identifier in both the watcher and automation.
- Do not expose the webhook publicly.
- Submitted metadata contains local filesystem paths.
- Remove sensitive information before sharing diagnostic logs.

## Roadmap

- [ ] Complete remaining recovery tests.
- [ ] Validate installation on independent environments.
- [ ] Dedicated Home Assistant filament dashboard.
- [ ] Improved print job correlation.
- [ ] Improved temporary metadata cleanup.
- [ ] Windows and Linux watcher support.
- [ ] Multiple AMS support.
- [ ] External spool support.
- [ ] Layer-specific filament consumption.
- [ ] Automated integration testing.
- [ ] Evaluate native Home Assistant integration.

## Contributing

Contributions, suggestions and compatibility reports are welcome. Include hardware configuration, software versions, relevant automation traces and reproducible steps when reporting issues. Consult the [Troubleshooting Guide](docs/troubleshooting.md) first.

## Related projects

- [Home Assistant](https://www.home-assistant.io/)
- [Spoolman](https://github.com/Donkie/Spoolman)
- [Bambu Lab Home Assistant Integration](https://github.com/greghesp/ha-bambulab)
- [Bambu Studio](https://github.com/bambulab/BambuStudio)

## Disclaimer

AMS AutoSpool is an independent community project and is not affiliated with or endorsed by Bambu Lab, Home Assistant or Spoolman. The software is provided as-is. Always verify filament profiles, temperature settings and inventory values before relying on automated filament management.

## License

This project is released under the [MIT License](LICENSE).
