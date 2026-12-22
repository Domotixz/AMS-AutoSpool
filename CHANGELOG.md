# Changelog

## Unreleased

- Added a notification at the start of a print when it needs more filament than is left on a spool. Tested with simulated data only, not yet with a real print.
- Spoolman's "last used" time is now updated for every spool involved when print consumption is booked, for completed and failed prints. Requires updating both `rest.yaml` and `print_consumption.yaml`.
- Maintainer verified the update with a completed single-color print. Failed prints and recovery after a restart have not yet been verified for this change.
- Documented the last-used time, the upgrade steps and errors caused by an unreplaced `YOUR_SPOOLMAN_IP` placeholder.

## v0.4.0-beta (2026-12-09)

- Added persistent SQLite booking history, keyed by print fingerprint and spool ID.
- Integrated history recording after successful Spoolman updates, with error handling before active-state cleanup.
- Added database setup and upgrade instructions.
- Maintainer confirmed failed-print accounting and manual history recovery. Independent clean installation and full dashboard verification remain pending.
- Printer-initiated prints remain unsupported for reliable automatic accounting; stale metadata may be used. Start prints from Bambu Studio.
- Added an optional read-only SQLite print history web dashboard with a dark Dutch interface, statistics, charts, filters, sorting, CSV export and automatic refresh.
- Added Docker Compose deployment on host port 8288 and installation documentation.

## v0.3.1-beta (2026-12-07)

- Added per-print consumption logs with task name, result, spool ID, filament name, individual and total print consumption, cumulative consumption and calculated remaining weight.
- Persisted logging details alongside absolute accounting targets for recovery.
- Documented the risk of missing or incorrect accounting for prints started directly on the printer.
- Maintainer verified the new logging on a completed single-color print. Recovery and failed-print logging remain unvalidated.

## v0.3.0-beta (2026-12-07)

- Added a Java 8+ Swing QR Label Manager, tested by the maintainer on macOS 12.6 as both an app and JAR.
- Single-window spool selection, label format and content selection, preview and CUPS printing.
- [Download the Java Label Manager (v0.3.0-beta)](https://github.com/Domotixz/AMS-AutoSpool/releases/tag/v0.3.0-beta). QR assignment remains experimental.


All notable changes to AMS AutoSpool will be documented in this file.

The project follows Semantic Versioning.

## [0.2.0-beta] - 2026-12-06

### Added

- Experimental QR code support as an alternative to NFC tags.
- Interactive Python QR code label generator.
- Automatic retrieval of filament information from Spoolman.
- DYMO LabelWriter 400 support.
- DYMO 99012 and 99017 label formats.
- Full filament labels and QR-code-only labels.
- Print preview and direct printing.

### Changed

- Updated README with QR code support.
- Extended installation documentation.
- Existing NFC identification remains supported.
- No changes to the existing Home Assistant automations.

### Known limitations

- QR code scanning and automatic AMS assignment require end-to-end validation.
- Label printing currently targets macOS and CUPS.
- Other printer models have not been tested.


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
- Python watcher metadata discovery validated on macOS only; other desktop platforms remain unvalidated.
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
- Validate watcher metadata discovery and automatic startup on additional operating systems.
- Multiple AMS support.
- External spool support.
- Layer-specific consumption accounting.
- Automated integration and recovery testing.
- Evaluation of a native Home Assistant integration.
