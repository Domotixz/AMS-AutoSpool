# Optional print history dashboard

The dashboard displays existing SQLite spool bookings in a browser. It provides a responsive dark interface, consumption statistics, charts by filament and recording day, search, filters, sortable columns, automatic refresh every 30 seconds and CSV export of all records. The interface is currently in Dutch.

## Requirements

- Docker with Compose.
- An existing AMS AutoSpool SQLite database containing the spool_bookings table.
- A working history recorder; the dashboard does not create bookings or backfill old prints.

The reference database path is /opt/ams-autospool-db/ams-autospool.sqlite. Adjust the volume source for your installation. No particular desktop OS is required.

## Installation

Copy the ams-history directory from the repository to /opt/ams-history (or another directory of your choice). Run:

    cd /opt/ams-history
    docker compose up -d

Open http://YOUR_DOCKER_HOST:8288 in your browser.

For an existing central Compose file, merge the ams-history service from [compose.yaml](../ams-history/compose.yaml) into its services section and replace the relative application volume source ./ with /opt/ams-history. Start only the new service using docker compose up -d ams-history from the central Compose directory.

Change the host port if 8288 is already occupied. Keep the internal port at 8080.

## Security and limitations

The database directory is mounted read-only and SQLite is opened with mode=ro. The dashboard has no authentication or TLS of its own; restrict access to trusted local networks. Do not expose it directly to the internet. CSV export includes all recorded bookings, regardless of UI filters. Dates represent booking timestamps, not necessarily print completion times.

The maintainer has confirmed the dashboard opens on the reference installation. A clean installation and all dashboard features have not been independently validated.
