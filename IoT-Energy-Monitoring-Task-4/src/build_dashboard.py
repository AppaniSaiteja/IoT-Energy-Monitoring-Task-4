"""Build a static HTML dashboard and QA-ready output from synthetic practice data."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "practice-data.csv"
OUTPUT = ROOT / "dashboard_data.csv"
HTML = ROOT / "dashboard.html"
STALE_AFTER_HOURS = 2

def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def load_rows(path=INPUT):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def validate_input_rows(rows):
    if not rows:
        raise ValueError("Input file contains no sensor readings.")
    required = {"timestamp", "sensor_id", "watts", "voltage", "status"}
    if not required.issubset(rows[0]):
        raise ValueError("Input is missing one or more required columns.")
    for row in rows:
        if float(row["watts"]) < 0:
            raise ValueError("Watts must be zero or greater.")
        if float(row["voltage"]) < 0:
            raise ValueError("Voltage must be zero or greater.")
    return rows

def build():
    rows = validate_input_rows(load_rows())
    # Use the newest timestamp in this fixed practice dataset as the reproducible
    # reference time. A reading older than two hours is labelled stale.
    as_of = max(parse_time(r["timestamp"]) for r in rows)
    output = []
    for r in rows:
        ts = parse_time(r["timestamp"])
        age_hours = (as_of - ts).total_seconds() / 3600
        output.append({
            **r,
            "age_hours": round(age_hours, 2),
            "stale": age_hours > STALE_AFTER_HOURS,
            "display_watts": int(r["watts"]),
            "display_voltage": int(r["voltage"]),
            "display_timestamp": r["timestamp"],
        })
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        fields = list(output[0].keys())
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)

    payload = json.dumps(output)
    html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>IoT Energy Monitoring | Dashboard QA</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6fb;color:#182235;font:15px Arial,sans-serif}
header{background:#14243d;color:white;padding:25px 5vw}header h1{margin:0 0 8px;font-size:25px}
main{max-width:1200px;margin:28px auto;padding:0 20px}.note{color:#53627a;font-size:13px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:20px 0}
.card{background:white;border-radius:12px;padding:18px;box-shadow:0 2px 9px #15243b12}.card b{display:block;font-size:26px;margin-top:8px}
.controls{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}input,select{padding:10px;border:1px solid #ccd5e2;border-radius:7px;background:white}
.table-wrap{overflow:auto;background:white;border-radius:12px}table{border-collapse:collapse;width:100%;min-width:800px}
th,td{text-align:left;padding:11px 13px;border-bottom:1px solid #e7ebf1;font-size:13px}th{background:#eaf0f8}
.pill{padding:4px 8px;border-radius:20px;font-weight:bold}.fresh{background:#d9f5e5;color:#17643b}.stale{background:#ffe4df;color:#9c3020}
footer{margin:25px 0;color:#69768a;font-size:12px}
</style></head><body>
<header><h1>IoT Energy Monitoring Dashboard</h1><div>Synthetic practice data · Dashboard QA view</div></header>
<main><p class="note" id="asof"></p><section class="cards">
<div class="card">Total readings<b id="total">—</b></div><div class="card">Average power<b id="avg">—</b></div>
<div class="card">Stale readings<b id="staleCount">—</b></div><div class="card">Fresh readings<b id="freshCount">—</b></div></section>
<div class="controls"><input id="search" placeholder="Search sensor ID"><select id="freshness"><option value="all">All readings</option><option value="fresh">Fresh only</option><option value="stale">Stale only</option></select></div>
<div class="table-wrap"><table><thead><tr><th>Timestamp</th><th>Sensor</th><th>Watts (W)</th><th>Voltage (V)</th><th>Status</th><th>Age (hours)</th><th>Freshness</th></tr></thead><tbody id="rows"></tbody></table></div>
<footer>Stale rule: a reading is stale when it is more than 2 hours older than the newest timestamp in this supplied dataset. This is a reproducible QA reference, not a live clock.</footer>
</main><script>
const data = __DATA__;
const newest = data.reduce((a,b)=>a.timestamp>b.timestamp?a:b).timestamp;
document.getElementById('asof').textContent='Reference time: '+newest+' | Stale threshold: > 2 hours';
document.getElementById('total').textContent=data.length;
document.getElementById('avg').textContent=(data.reduce((s,r)=>s+Number(r.watts),0)/data.length).toFixed(1)+' W';
document.getElementById('staleCount').textContent=data.filter(r=>r.stale).length;
document.getElementById('freshCount').textContent=data.filter(r=>!r.stale).length;
function render(){const q=document.getElementById('search').value.toLowerCase(),f=document.getElementById('freshness').value;
const filtered=data.filter(r=>r.sensor_id.toLowerCase().includes(q)&&(f==='all'||(f==='stale'?r.stale:!r.stale)));
document.getElementById('rows').innerHTML=filtered.map(r=>`<tr><td>${r.display_timestamp}</td><td>${r.sensor_id}</td><td>${r.display_watts}</td><td>${r.display_voltage}</td><td>${r.status}</td><td>${r.age_hours}</td><td><span class="pill ${r.stale?'stale':'fresh'}">${r.stale?'STALE':'FRESH'}</span></td></tr>`).join('');}
document.getElementById('search').addEventListener('input',render);document.getElementById('freshness').addEventListener('change',render);render();
</script></body></html>"""
    HTML.write_text(html.replace("__DATA__", payload), encoding="utf-8")
    print("Dashboard created:", HTML.name)
    print("QA data created:", OUTPUT.name)
    print("Readings:", len(output), "| stale:", sum(r["stale"] for r in output),
          "| fresh:", sum(not r["stale"] for r in output))

if __name__ == "__main__":
    build()
