"""Print Home Assistant QR labels for Spoolman spools on macOS."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
from urllib.request import urlopen

import qrcode
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

SPOOLMAN = "http://YOUR_SPOOLMAN_IP:7912"
PRINTER = "YOUR_DYMO_PRINTER_NAME"

# Width, height, QR size, left margin (all in mm), and CUPS media code.
LABELS = {
    "99012": (88.9, 36, 30, 2, "w102h252"),
    "99017": (50.8, 12.7, 11, 1, "w36h144"),
}


def choose(prompt, options):
    print(prompt)
    for index, option in enumerate(options, start=1):
        print(f"  {index}. {option}")
    while True:
        answer = input("> ").strip()
        for index, option in enumerate(options, start=1):
            if answer == str(index):
                return option
        print("Enter one of the displayed numbers.")


def fetch_spool(spool_id):
    url = f"{SPOOLMAN.rstrip('/')}/api/v1/spool/{spool_id}"
    with urlopen(url, timeout=10) as response:
        return json.load(response)


def home_assistant_url(spool):
    raw_tag = (spool.get("extra") or {}).get("nfc_tag")
    tag = json.loads(raw_tag) if isinstance(raw_tag, str) else None
    if not isinstance(tag, str) or not tag.strip():
        raise ValueError("This spool has no registered nfc_tag in Spoolman.")
    return "https://www.home-assistant.io/tag/" + quote(tag.strip(), safe="")


def make_pdf(path, spool, url, label, full):
    width, height, qr_size, margin, _ = LABELS[label]
    qr = qrcode.QRCode(border=4)
    qr.add_data(url)
    image = qr.make_image(fill_color="black", back_color="white")
    pdf = canvas.Canvas(str(path), pagesize=(height * mm, width * mm))
    pdf.translate(height * mm, 0)
    pdf.rotate(90)
    left = margin if full else (width - qr_size) / 2
    pdf.drawImage(
        ImageReader(image.get_image().convert("RGB")),
        left * mm, (height - qr_size) / 2 * mm, qr_size * mm, qr_size * mm,
    )

    if full:
        filament = spool["filament"]
        vendor = (filament.get("vendor") or {}).get("name") or ""
        lines = ("AMS AutoSpool", vendor, filament.get("name") or "",
                 filament.get("material") or "")
        x = (margin + qr_size + 2) * mm
        available = (width - margin) * mm - x
        size = 5.5 if label == "99017" else 10
        pdf.setFont("Helvetica", size)
        for index, line in enumerate(lines, start=1):
            while line and pdf.stringWidth(line, "Helvetica", size) > available:
                line = line[:-1]
            pdf.drawString(x, height * mm - index * (height * mm / 5), line)
    pdf.showPage()
    pdf.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spool_id", type=int, help="Spoolman spool ID")
    args = parser.parse_args()
    if args.spool_id < 1:
        parser.error("spool_id must be positive")

    try:
        spool = fetch_spool(args.spool_id)
        url = home_assistant_url(spool)
        label = choose("DYMO label format", tuple(LABELS))
        full = choose("Label content", ("Full filament label", "QR code only"))
        mode = choose("Output", ("Preview", "Print directly", "Cancel"))
        if mode == "Cancel":
            return

        with TemporaryDirectory(prefix="ams-autospool-") as directory:
            path = Path(directory) / f"spool_{args.spool_id}.pdf"
            make_pdf(path, spool, url, label, full == "Full filament label")
            if mode == "Preview":
                subprocess.run(["/usr/bin/open", "-a", "Preview", str(path)], check=True)
                if choose("Print this label?", ("Print", "Cancel")) == "Cancel":
                    return
            subprocess.run(
                ["/usr/bin/lp", "-d", PRINTER, "-n", "1",
                 "-o", f"PageSize={LABELS[label][4]}",
                 "-o", "DymoContinuousPaper=0", "-o", "scaling=100", str(path)],
                check=True,
            )
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Label error: {error}\n")
    except (EOFError, KeyboardInterrupt):
        parser.exit(130, "\nCancelled.\n")


if __name__ == "__main__":
    main()
