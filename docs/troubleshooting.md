# AMS AutoSpool – Troubleshooting Guide

## 1. Troubleshooting principles

AMS AutoSpool consists of several independent components. Identify which component is failing before modifying the configuration.

Do not manually execute consumption accounting actions without understanding their effect on the Spoolman inventory.

## 2. Common problems

| Symptom | Component to investigate |
|---|---|
| NFC scan does nothing | Home Assistant Companion App |
| NFC tag is detected but spool is not recognized | Spoolman |
| AMS slot is not configured | NFC automation |
| Incorrect filament temperatures | Spoolman filament profile |
| Removed spool remains assigned to AMS | Spool removal automation |
| No print data is received | Python watcher or webhook |
| Print consumption is not registered | Print consumption automation |
| Incorrect remaining filament weight | Print data or spool mapping |
| Last-used time is not updated after a print | REST commands and print consumption automation |
| Log errors mention `YOUR_SPOOLMAN_IP` | Placeholder address left in `rest.yaml` |
| New prints are not registered | Persistent active print state |
| Watcher stops after logout | Watcher process supervisor (LaunchAgent on macOS) |

## 3. NFC tag is not detected

Open Home Assistant Developer Tools and select Events.

Listen for the following event:

    tag_scanned

Scan the NFC tag.

A successful scan should generate an event containing a tag_id.

If no event is received, the problem occurs before AMS AutoSpool processes the tag.

Some manufacturer NFC or RFID tags cannot trigger automatic scanning through the Home Assistant Companion App, even when they can be read manually.

Use a compatible NFC tag registered through Home Assistant.

## 4. NFC tag is detected but the spool is not recognized

Verify the following properties in Spoolman:

- The spool is not archived.
- The nfc_tag extra field exists.
- The field contains the exact Home Assistant tag ID.
- The NFC identifier is unique.

The nfc_tag field must be configured as a Text field at spool level.

## 5. AMS slot is not configured

Open the trace of the NFC filament automation.

Identify the action or condition where execution stopped.

The automation requires:

- A successful Spoolman API response.
- A matching spool.
- A valid Bambu filament identifier.
- Valid minimum and maximum nozzle temperatures.
- An AMS tray changing from empty to occupied within 60 seconds.

The spool must be inserted after scanning the NFC tag.

If the timeout expires, the spool location is set to Storage.

## 6. Incorrect filament profile or temperatures

Verify the filament configuration in Spoolman.

Required extra fields:

- bambu_filament_id
- nozzle_min_temp
- nozzle_max_temp

The automation provides fallback temperatures for the following profiles:

| Profile | Minimum | Maximum |
|---|---|---|
| GFL99 – Generic PLA | 190°C | 240°C |
| GFG99 – Generic PETG | 220°C | 270°C |

Explicit temperatures configured in Spoolman take precedence over fallback values.

Always use temperatures appropriate for the actual filament.

## 7. Removed spool remains assigned to an AMS slot

Open the trace of the spool removal automation.

Verify that the AMS tray's empty attribute changed from false to true.

Check the corresponding spool location in Spoolman.

Expected location format:

    AMS Slot 1

The automation requires exactly one non-archived spool assigned to the affected slot.

If no matching spool or multiple matching spools are found, the automation stops without modifying the inventory.

## 8. Python watcher is not running

On macOS, execute:

    launchctl list | grep nl.bambu.spoolman

A listed service does not necessarily mean that its process is currently running. Check the PID and exit status.

Inspect the standard output log:

    tail -n 50 ~/bambu_spoolman.log

Inspect the standard error log:

    tail -n 50 ~/bambu_spoolman_error.log

After correcting an identified configuration problem, restart the watcher:

    launchctl kickstart -k gui/$(id -u)/nl.bambu.spoolman

## 9. Python watcher cannot find Bambu Studio files

The watcher monitors the `bamboo_model` directory inside the temporary directory returned by Python's `tempfile.gettempdir()`. The reference metadata location has been validated on macOS only.

Display the configured temporary directory:

    /usr/bin/python3 -c 'import tempfile; print(tempfile.gettempdir())'

The watcher must run in the same relevant user environment as Bambu Studio.

The reference implementation depends on Bambu Studio creating temporary 3MF files containing:

    Metadata/slice_info.config

Changes to Bambu Studio's internal file structure or temporary file handling may affect compatibility.

## 10. Webhook communication fails

Inspect the Python watcher log.

Verify the following configuration values:

- HA_URL
- WEBHOOK_ID
- VERIFY_SSL

The webhook identifier must match the Home Assistant automation.

The computer running the watcher must be able to access Home Assistant.

If certificate verification fails, configure certificate trust. Disabling SSL verification is possible but reduces connection security.

A successful HTTP response indicates that the webhook request was accepted. It does not independently confirm successful filesystem storage.

## 11. Print data is not stored

For a Docker installation with a container named homeassistant, execute:

    docker exec homeassistant ls -lah /config/bambu_prints

Received print data should appear as JSON files with SHA-256 fingerprints as filenames.

If no files are present, inspect the trace of the webhook automation and the result of the bambu_save_print_data shell command.

The directory must exist and be writable.

Python 3 must be available inside the Home Assistant runtime.

## 12. Persistent fingerprint history

Inspect the fingerprint history in the watcher user's home directory (Unix-like shell example):

    cat ~/.bambu_spoolman_sent.json

This file is created after the first successful webhook submission.

The watcher reloads the history during startup.

The startup log reports the number of known fingerprints.

Do not delete the history file during normal operation. Deleting it allows previously processed files to be submitted again.

Fingerprint persistence does not guarantee unique identification of actual printer jobs.

## 13. Print consumption is not registered

Inspect the trace of the print consumption automation.

Print registration requires:

- A transition to the running state.
- No existing active print.
- Available slicer consumption data.
- A valid ams_mapping attribute.
- Exactly one matching non-archived Spoolman spool per required AMS slot.
- Matching filament materials.

Every filament entry must have a valid spool assignment.

The automation does not require identical slicer and Spoolman colors.

### No warning when a spool is almost empty

The warning is sent only when the print has been registered and the estimated consumption exceeds the remaining weight in Spoolman. Check that the remaining weight is correct and that current print data was received from Bambu Studio. With outdated print data, the warning can be missing or wrong.

### Last-used time is not updated

If the weight is updated but the last-used time is not, check that both `rest.yaml` and the print consumption automation are the current versions, and that the REST commands were reloaded after the change.

If Home Assistant logs a timeout or connection error for `http://YOUR_SPOOLMAN_IP:7912`, the placeholder in `rest.yaml` was not replaced. Enter your Spoolman address and reload the REST commands. A print that finished in the meantime has not been accounted for and remains in the active print state. Check this state (section 14) before starting another print.

## 14. Inspecting active print state

For the reference Docker installation, execute:

    docker exec homeassistant cat /config/bambu_prints/active_print.json

The file may contain the following properties:

| Property | Purpose |
|---|---|
| fingerprint | Reference to the received print data |
| start_time | Print registration timestamp |
| progress | Latest recorded print percentage |
| usage | Associated spool IDs and expected consumption |
| targets | Absolute accounting targets |
| last_used | UTC time sent to Spoolman as the last-used time |

The targets and last_used properties are added when consumption accounting begins.

The absence of an active print file is normal when no print is registered and no accounting operation is pending.

## 15. Incorrect filament consumption

AMS AutoSpool uses estimated consumption from Bambu Studio rather than physical weight measurements.

Possible causes of discrepancies include:

- Incorrect spool-to-slot registration.
- Incorrect initial inventory values.
- Unrelated slicer metadata being selected.
- Manual inventory modifications.
- Multiple plates contained in the slicer metadata.
- Proportional consumption estimation for failed prints.

The latest received print data is selected by file modification time.

There is currently no guaranteed unique association between that file and the actual printer job.

### Reading consumption logs (v0.3.1-beta)

In Home Assistant system logs, search for `Bambu print consumption successfully recorded`. The entry includes the print name, result, spool ID, filament name, consumption for this print, cumulative consumption, calculated remaining weight and total consumption for the print. For Docker:

    docker logs --since 2h homeassistant 2>&1 | grep -A 15 "Bambu print consumption successfully recorded"

The cumulative value is not the weight of the individual print. Remaining weight is calculated from the inventory before accounting, not independently read back after the update. Older pending accounting records may still produce the previous cumulative-only log format.

Prints started directly on the printer without fresh Bambu Studio metadata are not reliably accounted for: accounting may be skipped or stale metadata may be selected. Start prints from the monitored Bambu Studio instance.

## 16. Failed or cancelled prints

When the printer reports the failed state, the automation estimates consumption using the latest stored print progress.

    Estimated consumption = Total estimated consumption × Progress / 100

This calculation is applied separately to each filament.

The actual consumption of individual colors may differ significantly.

Cancelled print accounting has not yet been fully validated. A cancellation that does not produce the failed state is not handled by the current failure trigger.

## 17. Interrupted consumption accounting

If accounting is interrupted after absolute targets have been persisted, the active print file retains those targets.

The automation is designed to reload and reapply them after a Home Assistant restart.

Do not manually modify the affected spool weights while accounting is pending.

Recovery is not guaranteed if the print completion event was missed before accounting targets were calculated.

Do not delete active_print.json before establishing whether consumption has already been recorded.

Deleting this file may result in lost accounting information.

## 18. Older print data files remain

Bambu Studio may create multiple temporary files containing identical or similar consumption information.

Different file paths generate different fingerprints.

After successful accounting, AMS AutoSpool removes only the processed fingerprint file and active print state.

Older unrelated JSON files may remain.

Automatic cleanup of unused print metadata is not implemented.

Do not remove files belonging to an active or pending print.

## 19. Reporting an issue

When reporting an issue on GitHub, include:

- AMS AutoSpool version or repository commit.
- Printer model.
- AMS model.
- Bambu Studio version.
- Operating system version.
- Home Assistant version and installation type.
- Bambu Lab integration version.
- Spoolman version.
- Description of the problem.
- Steps to reproduce the problem.
- Expected and actual behavior.
- Relevant automation trace.
- Relevant log messages.

Remove personal information, internal IP addresses, webhook identifiers, usernames and credentials before submitting diagnostic information.

## 20. Validation status

AMS AutoSpool is an early beta project.

The core NFC registration, AMS configuration, spool location management and successful multi-color consumption accounting have been demonstrated on the reference installation.

Duplicate suppression after restart, failed print accounting and interrupted accounting recovery still require further validation.

The troubleshooting procedures are based on the reference implementation and its source code. Not every possible failure scenario has been reproduced independently.
