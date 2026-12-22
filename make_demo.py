"""Build demo_state.json from a snapshot of the live dashboard state.

Every real detail is replaced: zone and street names, printer names, IPs,
serials and the event log. Only the map shapes, printer models and
supply readings are kept, so the demo looks real but reveals nothing.

    python make_demo.py <live_state.json>
"""
import json
import random
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
random.seed(7)

ZONES = [
    "ASSEMBLY HALL A", "METAL WORKS", "R&D LAB", "QUALITY CONTROL", "UPHOLSTERY",
    "PACKAGING", "MAIN GATE", "PAINT SHOP", "PANEL LINE", "MAINTENANCE",
    "CNC WORKSHOP", "TREASURY", "TRAINING CENTER", "RAW MATERIALS", "WOOD SHOP",
    "FINISHED GOODS", "SECURITY OFFICE", "SPARE PARTS STORE", "DESIGN CENTER", "IT ROOM",
]
STREETS = [
    "NORTH ROAD", "EAST AVENUE", "MAIN STREET", "LOGISTICS ROAD", "YARD",
    "WEST ROAD", "STORE STREET", "SOUTH ROAD", "OFFICE AVENUE",
]
DEPTS = [
    "Finance", "HR", "IT", "Purchasing", "Quality", "Warehouse", "Production",
    "Maintenance", "Sales", "Design", "Logistics", "Security", "Planning",
    "Admin", "Stores", "Paint Shop", "R&D", "Treasury", "Shipping", "Training",
    "Reception", "Engineering", "Workshop",
]


def main(src):
    st = json.loads(Path(src).read_text(encoding="utf-8-sig"))
    lay = st["layout"]

    zone_map = dict(zip(lay["zones"], ZONES))
    lay["zones"] = {zone_map[k]: v for k, v in lay["zones"].items()}
    for street, name in zip(lay["streets"], STREETS):
        street["t"] = name

    ip_map, name_map = {}, {}
    for i, p in enumerate(st["printers"]):
        new_ip = f"10.20.{i // 10 + 1}.{(i % 10) * 7 + 11}"
        ip_map[p["ip"]] = new_ip
        brand = re.search(r"\b(HP|RICOH|Kyocera|Triumph-Adler|TA|FS-|P-|ECOSYS)[\w\- ]*", p["name"])
        model = (brand.group(0) if brand else p.get("model") or "Laser Printer").replace(" series", "").strip()
        name_map[p["name"]] = f"{DEPTS[i % len(DEPTS)]} {model}"
        p["ip"] = new_ip
        p["name"] = name_map.get(p["name"])
        p["serial"] = "DEMO" + "".join(random.choice("0123456789ABCDEFGHJKLMNPRSTUVWXYZ") for _ in range(6))
        p["location"] = random.choice(["Ground Floor", "1st Floor", "2nd Floor", "Workshop", "Office"])
        if p.get("pages"):
            p["pages"] = random.randint(8_000, 240_000)
    lay["nodes"] = {ip_map[k]: v for k, v in lay["nodes"].items() if k in ip_map}
    # Keep printer icons off the zone titles so every label reads cleanly.
    for z in lay["zones"].values():
        for n in lay["nodes"].values():
            if z["x"] <= n["x"] <= z["x"] + z["w"] and z["y"] - 6 <= n["y"] < z["y"] + 18:
                n["y"] = z["y"] + 22

    # A fresh, made-up event log over the last two days.
    now = time.time()
    samples = [("Out of paper", "critical", 3600), ("Paper jam", "critical", 1500),
               ("Toner low: Black (9%)", "warning", 86000), ("Cover open", "critical", 240),
               ("Printer not responding", "critical", 5400), ("Paper tray open", "critical", 600),
               ("Waste toner box nearly full", "warning", 40000)]
    events = []
    printers = st["printers"]
    for n in range(24):
        title, sev, dur = random.choice(samples)
        p = random.choice(printers)
        started = now - random.randint(600, 2 * 86400)
        ended = started + dur if started + dur < now else None
        events.append({"id": 1000 - n, "ip": p["ip"], "name": p["name"], "key": title, "severity": sev,
                       "title": title, "title_en": title, "started": started, "ended": ended,
                       "notified": started + 30, "closed": 1 if ended else 0, "unseen": 0})
    events.sort(key=lambda e: e["started"], reverse=True)
    st["events"] = events

    (HERE / "demo_state.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"demo_state.json: {len(printers)} printers, {len(lay['zones'])} zones, {len(events)} events")


if __name__ == "__main__":
    main(sys.argv[1])
