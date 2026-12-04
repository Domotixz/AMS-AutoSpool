# Changelog

All notable changes to AMS AutoSpool will be documented in this file.

The project follows Semantic Versioning.

## [0.1.0-beta] – Initial beta release (planned)

### Added

#### Filament management

- NFC-based filament spool identification.
- Automatic AMS slot detection.
- Automatic filament profile configuration.
- Automatic filament color configuration.
- Configurable nozzle temperature ranges.
- Fallback profiles for Generic PLA and Generic PETG.
- Support for third-party filament manufacturers.
- Automatic spool location tracking in Spoolman.
- Automatic first-used and last-used timestamp registration.
- Automatic storage registration after spool removal.
- NFC registration timeout handling.

#### Consumption tracking

- Automatic extraction of filament consumption from Bambu Studio 3MF files.
- Python-based temporary file monitoring.
- JSON-based communication with Home Assistant.
- Automatic mapping of slicer filament IDs to AMS slots.
- Multi-color filament consumption accounting.
- Persistent active print state.
- Print progress tracking.
- Proportional consumption estimation for failed prints.
- Absolute weight updates in Spoolman.
- Recovery mechanism for interrupted accounting operations.

#### Persistence and reliability

- SHA-256 file fingerprints.
- Persistent fingerprint history.
- Atomic replacement of active print state.
- Persistent accounting targets.
- Sequential automation execution.
- Validation of spool assignments.
- Cleanup of processed print data.

#### macOS integration

- Automatic Python watcher startup using LaunchAgent.
- Automatic watcher restart after process termination.
- Configurable Home Assistant endpoint.
- Configurable HTTPS certificate verification.
- Persistent diagnostic logs.

#### Documentation

- Project README.
- Installation and configuration guide.
- System architecture documentation.
- Troubleshooting guide.
- Documented compatibility requirements.
- Documented security considerations.
- Documented known limitations.

### Verified functionality

- NFC spool identification.
- Automatic AMS configuration.
- Spool location management.
- NFC timeout handling.
- Filament metadata extraction.
- Successful multi-color consumption accounting.
- Automatic Python watcher startup.
- Persistent fingerprint storage.

### Pending validation

- Duplicate submission prevention after watcher restart.
- Failed and cancelled print accounting.
- Interrupted accounting recovery.
- Installation on an independent environment.

### Known limitations

- One AMS unit with four slots.
- macOS-based Python watcher.
- No external spool accounting.
- No guaranteed unique print job correlation.
- No validated multi-plate support.
- Estimated rather than physically measured filament consumption.
- Limited recovery from missed print completion events.
- Older unused print metadata may remain on disk.

### Tested hardware

- Bambu Lab P2S
- AMS 2 Pro

## [Unreleased]

### Planned

- Dedicated Home Assistant filament management dashboard.
- Improved print job correlation.
- Improved print metadata cleanup.
- Cross-platform watcher support.
- Multiple AMS support.
- External spool support.
- Layer-specific consumption accounting.
- Automated integration and recovery testing.
- Evaluation of a native Home Assistant integration.
