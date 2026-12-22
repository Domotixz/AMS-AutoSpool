# AMS AutoSpool – System Architecture

![AMS AutoSpool system architecture](../architecture.png)

## 1. Introduction

AMS AutoSpool is an event-driven filament management system integrating Bambu Lab, Home Assistant, Bambu Studio and Spoolman.

The system consists of loosely coupled components communicating through Home Assistant events, the Bambu Lab integration, HTTP webhooks and REST API requests.

No modifications to the printer firmware are required. The core Home Assistant and Spoolman workflows do not depend on the desktop operating system. The slicer watcher is needed only for automatic consumption tracking.

## 2. Design objectives

- Minimize manual filament management.
- Support third-party filament manufacturers.
- Automatically identify physical filament spools.
- Dynamically configure AMS slots.
- Maintain centralized filament inventory.
- Track consumption for multi-color prints.
- Persist active print state across restarts.
- Reduce the risk of duplicate consumption accounting.
- Use existing integrations and standard interfaces.

## 3. System components

| Component | Responsibility |
|---|---|
| NFC tag | Physical spool identification |
| Home Assistant Companion App | NFC scanning |
| Home Assistant | Central automation and coordination |
| Bambu Lab integration | Printer monitoring and AMS configuration |
| Bambu Lab P2S | Print execution |
| AMS 2 Pro | Physical filament handling |
| Bambu Studio | Slicing and consumption estimation |
| Python watcher | Metadata extraction and transmission |
| Spoolman | Central filament inventory |
| Optional process supervisor (macOS LaunchAgent in reference setup) | Python watcher lifecycle management |

## 4. Communication interfaces

| Source | Destination | Interface |
|---|---|---|
| Companion App | Home Assistant | NFC tag event |
| Home Assistant | Bambu Lab integration | Integration actions |
| Bambu Lab integration | Home Assistant | Entity state updates |
| Bambu Studio | Python watcher | Temporary 3MF files |
| Python watcher | Home Assistant | HTTP webhook |
| Home Assistant | Spoolman | REST API |
| Home Assistant | Local filesystem | Shell commands |

## 5. Filament identification workflow

The filament registration process is initiated by scanning an NFC tag.

1. Home Assistant receives a tag_scanned event.
2. The automation retrieves the Spoolman inventory.
3. The NFC identifier is matched against the nfc_tag field.
4. Archived spools are excluded.
5. The corresponding filament profile is retrieved.
6. Home Assistant waits for an AMS slot to become occupied.
7. The detected slot is configured using the Bambu Lab integration.
8. The Spoolman location and usage timestamps are updated.

The AMS slot does not need to be selected manually.

If no insertion is detected within 60 seconds, the spool location is set to Storage.

## 6. Filament profile management

Spoolman acts as the central source of filament metadata.

The following properties are used:

| Property | Purpose |
|---|---|
| Spool ID | Unique inventory identifier |
| NFC tag | Physical spool identification |
| Material | Filament material |
| Color HEX | AMS color configuration |
| Bambu filament ID | Bambu Lab profile identifier |
| Minimum nozzle temperature | Lower temperature boundary |
| Maximum nozzle temperature | Upper temperature boundary |
| Location | Physical spool assignment |
| Used weight | Recorded filament consumption |

The automation prefers explicit nozzle temperatures configured in Spoolman.

Fallback temperature ranges are available for Generic PLA and Generic PETG.

## 7. Spool removal workflow

Home Assistant monitors the empty attribute of all four AMS tray entities.

When a tray changes from occupied to empty:

1. The previous AMS slot number is retrieved.
2. Spoolman inventory is queried.
3. The automation searches for the non-archived spool assigned to that location.
4. If exactly one matching spool exists, its location is changed to Storage.

Ambiguous assignments are not modified.

## 8. Bambu Studio metadata extraction

Bambu Studio generates temporary 3MF files during slicing and print preparation.

The Python watcher recursively monitors the `bamboo_model` directory inside the temporary directory returned by Python's `tempfile.gettempdir()`. The metadata location has been validated on macOS; other platforms remain unvalidated.

A 3MF file is a ZIP-based archive.

The watcher extracts the following internal metadata file:

    Metadata/slice_info.config

This file contains XML-based slicing information.

For each filament entry, the watcher extracts:

| Field | Description |
|---|---|
| id | Slicer filament identifier |
| material | Filament material |
| color | Filament color |
| weight | Estimated consumption in grams |
| length | Estimated consumption in meters |

The extracted information is converted into JSON and submitted to Home Assistant.

The current implementation processes filament entries from all plates contained in the metadata.

## 9. Fingerprint management

The watcher generates a SHA-256 fingerprint using the combination of:

- The local 3MF file path.
- The extracted XML metadata.

Previously submitted fingerprints are stored in:

    ~/.bambu_spoolman_sent.json

The history file is updated using temporary file replacement.

On startup, the watcher reloads the stored fingerprint history.

This mechanism is designed to prevent repeated submissions of previously processed file content.

It does not provide a unique printer job identifier.

Identical metadata stored under different file paths produces different fingerprints.

A crash between webhook submission and fingerprint persistence may result in repeated submission.

## 10. Persistent print data storage

Home Assistant stores incoming print data in:

    /config/bambu_prints/

Each received payload is stored using its fingerprint as the filename:

    FINGERPRINT.json

The active print is stored separately:

    active_print.json

This file contains:

- Print fingerprint.
- Registration timestamp.
- Latest recorded print progress.
- Associated Spoolman spool IDs.
- AMS slot assignments.
- Estimated consumption per spool.
- Absolute accounting targets, once calculated.

Active print state is updated using temporary file replacement.

## 11. Print registration

When the printer transitions to running, the consumption automation:

1. Checks that no active print is already registered.
2. Retrieves the most recently received print data.
3. Reads the printer's ams_mapping attribute.
4. Matches slicer filament IDs to AMS tray indexes.
5. Resolves the associated Spoolman spool IDs.
6. Verifies that the filament materials match.
7. Requires a valid assignment for every filament entry.
8. Persists the active print state.
9. Sends a notification for every spool whose remaining weight in Spoolman is lower than the estimated consumption.

The warning does not pause or stop the print. Consumption of several filament entries on the same spool is added together. Spools without a known remaining weight are skipped.

The current implementation supports AMS index 0.

Color equality is not required because slicer colors may differ from the physical filament colors registered in Spoolman.

## 12. Print progress tracking

During printing, Home Assistant monitors the printer's progress percentage.

Progress values are accepted only when they are:

- Numeric.
- Between 0 and 100.
- Equal to or greater than the previously stored value.

The latest accepted progress is persisted in the active print file.

## 13. Consumption accounting

### Successfully completed prints

The full estimated filament consumption is recorded.

    Recorded consumption = Estimated consumption

### Failed prints

Consumption is estimated using the last stored print progress.

    Recorded consumption = Estimated consumption × Progress / 100

This calculation is applied independently to each filament.

For multi-color prints, actual consumption may differ significantly because individual colors are not necessarily consumed uniformly throughout the print.

### Absolute weight calculation

Consumption is grouped by Spoolman spool ID.

For each spool, the new absolute used weight is calculated:

    Target used weight = Existing used weight + Recorded consumption

The calculated targets are persisted before any inventory updates are performed.

### Last-used time

When accounting begins, normally as soon as the print ends, the automation persists the current UTC time as `last_used` together with the targets. For every spool involved, `last_used` is sent to Spoolman in the same request as the used weight. This applies to both completed and failed prints.

Scanning a spool also updates its last-used time, as described in the NFC workflow.

## 14. Interrupted accounting recovery

The automation updates Spoolman using absolute used weight values rather than repeatedly incrementing consumption.

If accounting is interrupted after the targets have been persisted, Home Assistant can reload and reapply those targets after a restart. The persisted `last_used` time is reused, so recovery does not change it to the time of the restart.

This design is intended to make accounting retries idempotent, provided that no other process modifies the affected spool weights.

Recovery is not guaranteed when the print finishes while Home Assistant is offline and accounting targets have not yet been calculated.

## 15. Cleanup

After all Spoolman updates return a successful HTTP status, the automation removes:

- The processed fingerprint JSON file.
- The active print state file.

Unrelated or older print data files are not automatically removed.

## 16. Concurrency management

Home Assistant automation execution modes are used to control concurrency.

| Automation | Mode |
|---|---|
| NFC filament registration | Single |
| Spool removal | Queued |
| Webhook reception | Queued |
| Consumption tracking | Queued |

The consumption automation processes events sequentially to reduce conflicting updates to active print state.

The separate automations do not share a global transaction lock.

## 17. Security considerations

- The webhook is restricted to local requests.
- Only HTTP POST requests are accepted.
- Incoming fingerprint strings are validated against a SHA-256 format.
- JSON payloads are Base64 encoded when passed to shell commands.
- Base64 encoding does not provide encryption or authentication.
- HTTPS certificate verification is enabled by default in the published watcher.
- The webhook identifier should be customized for individual installations.
- Spoolman and Home Assistant should not be unnecessarily exposed to public networks.
- Submitted payloads contain local file paths.

## 18. Architectural limitations

The current architecture has the following limitations:

- No guaranteed unique association between slicer metadata and the actual print job.
- No physical filament weight measurement.
- No layer-specific consumption accounting.
- No validated multi-plate support.
- No external spool accounting.
- No validated multiple-AMS support.
- No automatic cleanup of unrelated print metadata.
- No guaranteed end-to-end webhook delivery confirmation.
- No automatic recovery from every possible printer or Home Assistant interruption.

## 19. Future development

Potential architectural improvements include:

- Unique print job correlation.
- Layer-specific filament consumption.
- Multiple AMS support.
- External spool support.
- Improved metadata lifecycle management.
- Validate slicer metadata discovery and watcher startup on additional operating systems.
- Dedicated Home Assistant dashboard.
- Native Home Assistant integration.
- Automated integration and recovery testing.

## 20. Validation status

The core architecture has been tested on the reference Bambu Lab P2S and AMS 2 Pro installation.

Successful multi-color consumption accounting, NFC registration, automatic AMS configuration and spool location management have been demonstrated.

Duplicate suppression after restart, failed print accounting and interrupted accounting recovery require further validation.
