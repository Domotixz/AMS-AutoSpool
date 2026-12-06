## QR Code Support

AMS AutoSpool can use Home Assistant QR codes as an alternative to NFC tags.

The included Python label generator retrieves filament information directly from Spoolman and generates a QR code based on the registered tag ID.

### Features

- NFC-free spool identification
- Automatic QR code generation from Spoolman
- DYMO LabelWriter 400 support
- DYMO 99012 and 99017 label formats
- Full filament labels or QR-code-only labels
- Print preview or direct printing
- Designed to work with the existing Home Assistant automation

This provides an alternative for filament spools without compatible NFC tags.

### Requirements

- macOS
- Python 3
- Spoolman
- Home Assistant Companion App
- Python packages: `qrcode[pil]` and `reportlab`

### Usage

```bash
python3 spoolman_label.py 6
```

Replace `6` with the desired Spoolman spool ID.

### Status

Experimental QR code support. End-to-end scanning and automatic spool assignment require validation.
