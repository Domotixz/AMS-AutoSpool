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

Scan the NFC tag
