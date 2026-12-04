
import time
import zipfile
import tempfile
import json
import ssl
import hashlib
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

# AMS AutoSpool
# Bambu Studio filament consumption watcher

# --------------------------------------------------
# Configuration
# --------------------------------------------------

HA_URL = "https://YOUR_HOME_ASSISTANT_IP:8123"
WEBHOOK_ID = "bambu_spoolman_data"

VERIFY_SSL = True
POLL_INTERVAL = 2
REQUEST_TIMEOUT = 10

WATCH_DIR = Path(tempfile.gettempdir()) / "bamboo_model"
HISTORY_FILE = Path.home() / ".bambu_spoolman_sent.json"

# --------------------------------------------------
# Initialization
# --------------------------------------------------

WEBHOOK = (
    f"{HA_URL.rstrip('/')}/api/webhook/{WEBHOOK_ID}"
)

SSL_CONTEXT = (
    ssl.create_default_context()
    if VERIFY_SSL
    else ssl._create_unverified_context()
)

processed = {}

# Load previously submitted fingerprints
if HISTORY_FILE.exists():
    sent = set(json.loads(HISTORY_FILE.read_text()))
else:
    sent = set()


def save_history():
    """Persist submitted fingerprints using atomic replacement."""
    temp = HISTORY_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(sorted(sent)))
    temp.replace(HISTORY_FILE)


print("AMS AutoSpool watcher started", flush=True)
print(f"Watching directory: {WATCH_DIR}", flush=True)
print(f"Known fingerprints: {len(sent)}", flush=True)

# --------------------------------------------------
# Main processing loop
# --------------------------------------------------

while True:
    for file in WATCH_DIR.rglob("*.3mf"):
        try:
            stat = file.stat()
            signature = (stat.st_mtime_ns, stat.st_size)

            if processed.get(file) == signature:
                continue

            # Extract slicer metadata from the 3MF archive
            with zipfile.ZipFile(file) as archive:
                if "Metadata/slice_info.config" not in archive.namelist():
                    continue

                xml = archive.read("Metadata/slice_info.config")
                root = ET.fromstring(xml)

            filaments = []

            # Extract filament consumption for each plate
            for plate in root.findall("plate"):
                for filament in plate.findall("filament"):
                    filaments.append({
                        "id": int(filament.get("id")),
                        "material": filament.get("type"),
                        "color": filament.get("color"),
                        "weight": float(filament.get("used_g")),
                        "length": float(filament.get("used_m"))
                    })

            if not filaments:
                processed[file] = signature
                continue

            # Generate a fingerprint from file path and metadata
            fingerprint = hashlib.sha256(
                str(file).encode() + xml
            ).hexdigest()

            # Skip previously submitted fingerprints
            if fingerprint in sent:
                processed[file] = signature
                continue

            # Prepare filament consumption payload
            payload = {
                "file": file.name,
                "path": str(file),
                "fingerprint": fingerprint,
                "timestamp": datetime.now().astimezone().isoformat(),
                "filaments": filaments,
                "total_weight": round(
                    sum(f["weight"] for f in filaments), 3
                )
            }

            # Submit print data to Home Assistant
            request = urllib.request.Request(
                WEBHOOK,
                data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(
                request,
                context=SSL_CONTEXT,
                timeout=REQUEST_TIMEOUT
            ) as response:
                print(
                    f"\nHome Assistant: HTTP {response.status}",
                    flush=True
                )

            # Persist fingerprint after successful submission
            sent.add(fingerprint)
            save_history()

            print(json.dumps(payload, indent=2), flush=True)

            processed[file] = signature

        except Exception as error:
            print(f"Error: {error}", flush=True)

    time.sleep(POLL_INTERVAL)
