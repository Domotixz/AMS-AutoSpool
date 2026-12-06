import json
import urllib.request
import subprocess
import tempfile
import argparse
import qrcode

from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

# User configuration
SPOOLMAN = "http://YOUR_SPOOLMAN_IP:7912"
PRINTER = "YOUR_DYMO_PRINTER_NAME"

# Supported DYMO labels
LABELS = {
    "1": {
        "type": "99012",
        "width": 88.9,
        "height": 36,
        "pagesize": "w102h252",
        "qr_size": 30
    },
    "2": {
        "type": "99017",
        "width": 50.8,
        "height": 12.7,
        "pagesize": "w36h144",
        "qr_size": 11
    }
}

# Command line arguments
parser = argparse.ArgumentParser(
    description="AMS AutoSpool Label Generator"
)

parser.add_argument("spool_id", type=int)

args = parser.parse_args()
spool_id = args.spool_id

# Interactive menu
def menu(prompt, options):
    print()

    for key, description in options.items():
        print(f"{key}. {description}")

    while True:
        choice = input(f"\n{prompt}: ").strip()

        if choice in options:
            return choice

        print("Invalid choice.")

print("\nAMS AutoSpool Label Generator")
print("----------------------------")

# Select label format
choice = menu(
    "Select label format",
    {
        "1": "DYMO 99012 - 89 x 36 mm",
        "2": "DYMO 99017 - 50.8 x 12.7 mm"
    }
)

label = LABELS[choice]

width = label["width"]
height = label["height"]
qr_size = label["qr_size"]

# Select label content
qr_only = menu(
    "Select label content",
    {
        "1": "Full filament label",
        "2": "QR code only"
    }
) == "2"

# Select print mode
print_mode = menu(
    "Select print mode",
    {
        "1": "Preview",
        "2": "Print directly",
        "3": "Cancel"
    }
)

if print_mode == "3":
    raise SystemExit("Printing cancelled.")

# Retrieve spool data
with urllib.request.urlopen(
    f"{SPOOLMAN}/api/v1/spool/{spool_id}",
    timeout=10
) as response:
    spool = json.load(response)

filament = spool["filament"]

tag = json.loads(
    spool.get("extra", {}).get("nfc_tag", "null")
)

if not tag:
    raise SystemExit(
        "No tag ID registered in Spoolman."
    )

# Generate Home Assistant QR code
url = f"https://www.home-assistant.io/tag/{tag}"

qr = qrcode.QRCode(
    error_correction=qrcode.constants.ERROR_CORRECT_M,
    box_size=10,
    border=4
)

qr.add_data(url)
qr.make(fit=True)

image = qr.make_image(
    fill_color="black",
    back_color="white"
).get_image().convert("RGB")

# Filament information
vendor = (filament.get("vendor") or {}).get("name") or ""
name = filament.get("name") or ""
material = filament.get("material") or ""

# Generate PDF label
pdf = Path(tempfile.gettempdir()) / (
    f"spool_{spool_id}_{label['type']}.pdf"
)

c = canvas.Canvas(
    str(pdf),
    pagesize=(height * mm, width * mm)
)

c.translate(height * mm, 0)
c.rotate(90)

# QR position
qr_x = 2 if label["type"] == "99012" else 1
qr_y = (height - qr_size) / 2

c.drawImage(
    ImageReader(image),
    qr_x * mm,
    qr_y * mm,
    qr_size * mm,
    qr_size * mm
)

# Text position
text_x = qr_x + qr_size + 2
text_width = width - text_x - 2

# Text formatting
def text(value, y, size=9, bold=False):
    font = "Helvetica-Bold" if bold else "Helvetica"

    while (
        c.stringWidth(value, font, size) > text_width * mm
        and size > 3
    ):
        size -= 0.25

    while (
        value
        and c.stringWidth(value, font, size) > text_width * mm
    ):
        value = value[:-1]

    c.setFont(font, size)
    c.drawString(text_x * mm, y * mm, value)

# Full label layout
if not qr_only:

    if label["type"] == "99012":
        text("AMS AutoSpool", 29, 9, True)
        text(vendor, 21, 12, True)
        text(name, 14, 10)
        text(material, 7, 10)

    elif label["type"] == "99017":
        text("AMS AutoSpool", 9.2, 5.5, True)
        text(vendor, 6.7, 6, True)
        text(name, 4.2, 6)
        text(material, 1.7, 6)

c.showPage()
c.save()

# Print function
def print_label():
    subprocess.run(
        [
            "lp",
            "-d", PRINTER,
            "-n", "1",
            "-o", f"PageSize={label['pagesize']}",
            "-o", "DymoContinuousPaper=0",
            "-o", "scaling=100",
            str(pdf)
        ],
        check=True
    )

    print("Label submitted to printer.")

# Preview mode
if print_mode == "1":

    subprocess.run(
        ["open", str(pdf)],
        check=True
    )

    while True:
        answer = input(
            "\nPrint label? (y/n): "
        ).strip().lower()

        if answer in ("y", "n"):
            break

    if answer == "y":
        print_label()
    else:
        print("Printing cancelled.")

# Direct print mode
elif print_mode == "2":
    print_label()
