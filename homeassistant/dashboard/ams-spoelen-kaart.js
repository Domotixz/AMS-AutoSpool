class AmsSpoelenKaart extends HTMLElement {
  setConfig(config) {
    this.entity = config.entity || "sensor.ams_autospool_slots";
    this.heading = config.title || "AMS 2 Pro";
    this.previous = undefined;
    if (this.currentHass) this.hass = this.currentHass;
  }

  set hass(hass) {
    this.currentHass = hass;
    if (!this.entity) return;
    const entity = hass.states[this.entity];
    if (this.previous === entity && this.shadowRoot) return;
    this.previous = entity;
    this.render(entity);
  }

  getCardSize() {
    return 5;
  }

  render(entity) {
    const root = this.shadowRoot || this.attachShadow({ mode: "open" });
    root.innerHTML = `
      <style>
        ha-card { padding: 18px; }
        h2 { margin: 0 0 16px; font-size: 1.25rem; }
        .slots { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 132px), 1fr)); gap: 12px; }
        section { text-align: center; padding: 12px 8px; border: 1px solid var(--divider-color); border-radius: 12px; overflow-wrap: anywhere; }
        svg { display: block; width: min(100%, 112px); margin: 8px auto; }
        .label, .details { color: var(--secondary-text-color); font-size: .85rem; }
        strong { display: block; margin: 4px 0; }
        progress { display: block; width: 85%; margin: 8px auto 0; accent-color: var(--primary-color); }
      </style>
      <ha-card><h2></h2><div class="slots"></div></ha-card>`;
    root.querySelector("h2").textContent = this.heading;
    const grid = root.querySelector(".slots");
    if (entity?.state !== "online" || !Array.isArray(entity.attributes.slots)) {
      grid.textContent = "Spoolman-gegevens niet beschikbaar.";
      return;
    }

    for (const slot of entity.attributes.slots) {
      const tile = document.createElement("section");
      const assigned = slot.status === "assigned";
      const knownWeight = assigned && Number.isFinite(slot.remaining);
      const percentage = knownWeight && Number.isFinite(slot.initial) && slot.initial > 0
        ? Math.round(Math.max(0, Math.min(100, 100 * slot.remaining / slot.initial)))
        : null;
      const color = typeof slot.color === "string" && /^[0-9a-f]{6}$/i.test(slot.color)
        ? "#" + slot.color : "var(--secondary-text-color)";
      const radius = percentage === null ? 36 : 16 + 20 * Math.sqrt(percentage / 100);
      tile.innerHTML = `
        <div class="label"></div>
        <svg viewBox="0 0 100 100" aria-hidden="true">
          <circle cx="50" cy="50" r="44" fill="none" stroke="var(--secondary-text-color)" stroke-width="3"/>
          <circle cx="50" cy="50" r="39" fill="none" stroke="var(--divider-color)" stroke-width="2"/>
          ${assigned ? `<circle cx="50" cy="50" r="${radius}" fill="${color}" stroke="var(--divider-color)" stroke-width="1"/>` : ""}
          <circle cx="50" cy="50" r="15" fill="var(--card-background-color, white)" stroke="var(--secondary-text-color)" stroke-width="2"/>
        </svg>
        <strong></strong><div class="details"></div><div class="weight"></div>`;
      tile.querySelector(".label").textContent = "Slot " + slot.number;
      tile.querySelector("strong").textContent = assigned ? (slot.name || "Naam onbekend")
        : slot.status === "conflict" ? "Meerdere rollen gekoppeld" : "Geen rol gekoppeld";
      if (assigned) {
        tile.querySelector(".details").textContent = [slot.brand, slot.material].filter(Boolean).join(" · ");
        tile.querySelector(".weight").textContent = knownWeight
          ? new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 1 }).format(slot.remaining)
            + " g" + (percentage === null ? "" : " · " + percentage + "%")
          : "Gewicht onbekend";
      }
      if (percentage !== null) {
        const progress = document.createElement("progress");
        progress.max = 100;
        progress.value = percentage;
        progress.setAttribute("aria-label", "Resterend filament");
        tile.append(progress);
      }
      grid.append(tile);
    }
  }
}

if (!customElements.get("ams-spoelen-kaart")) {
  customElements.define("ams-spoelen-kaart", AmsSpoelenKaart);
}
