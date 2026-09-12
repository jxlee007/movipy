import urllib.request
import json
import sys

query = """[out:json][timeout:30];
(
  way["highway"~"primary|secondary|tertiary|residential|trunk"](19.071,72.872,19.081,72.883);
  way["building"](19.073,72.874,19.079,72.881);
);
out body;
>;
out skel qt;"""

url = "https://overpass-api.de/api/interpreter"
req = urllib.request.Request(url, data=query.encode("utf-8"), headers={"User-Agent": "GTAIndiaMVP/1.0"})

try:
    print("Sending query to Overpass API...")
    with urllib.request.urlopen(req, timeout=30) as resp:
        content = resp.read().decode("utf-8")
        data = json.loads(content)
        elements = data.get("elements", [])
        print(f"Success! Fetched {len(elements)} elements from OSM.")
        with open("osm_data.json", "w", encoding="utf-8") as f:
            json.dump(data, f)
except Exception as e:
    print("Overpass query error:", e)
