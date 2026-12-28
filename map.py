# Berlin blooms, step 1: the Berlin map with plain dots, made with Jinja
#
#   pip install pandas jinja2
#   python berlin_map.py
#
# It writes berlin_map.html next to this file. Open that with a double-click.

import json
import math
from pathlib import Path

import pandas as pd
from jinja2 import Environment

FOLDER = Path(__file__).parent
WIDTH = 1000
MARGIN = 10

COLOURS = {
    "Other origin": "#ee7fac",
    "EU15 (incl. UK)": "#257de0",
    "Turkey": "#f47230",
    "Arab League states": "#008a17",
    "Former Soviet Union": "#f2a600",
    "Other EU countries": "#00b894",
    "Poland": "#ec4647",
    "Not clearly assignable": "#8a8a8a",
    "Former Yugoslavia": "#6a4ce2",
}

# Part 1: read the shapes of the areas and the prepared dots
with open(FOLDER / "data" / "planungsraeume_447.geojson", encoding="utf-8") as f:
    features = json.load(f)["features"]
dots = pd.read_csv(FOLDER / "data" / "dots.csv", dtype={"raumid": str})


# Part 2: turn longitude and latitude into x and y on the page
def mercator(lon, lat):
    x = math.radians(lon)
    y = -math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return x, y      # y is negative because y grows downwards in SVG


corners = [mercator(lon, lat)
           for feature in features
           for lon, lat in feature["geometry"]["coordinates"][0]]
left = min(x for x, y in corners)
right = max(x for x, y in corners)
top = min(y for x, y in corners)
bottom = max(y for x, y in corners)

scale = (WIDTH - 2 * MARGIN) / (right - left)
height = round((bottom - top) * scale + 2 * MARGIN)


def to_page(lon, lat):
    x, y = mercator(lon, lat)
    return (round((x - left) * scale + MARGIN, 1),
            round((y - top) * scale + MARGIN, 1))


# Part 3: the lists that the template loops over
areas = [{
    "name": feature["properties"]["PLANRAUM"],
    "district": feature["properties"]["BEZIRK"],
    "points": [to_page(lon, lat)
               for lon, lat in feature["geometry"]["coordinates"][0]],
} for feature in features]

circles = []
for dot in dots.itertuples():
    x, y = to_page(dot.lon, dot.lat)
    circles.append({"x": x, "y": y, "colour": COLOURS[dot.group]})

counts = dots["group"].value_counts()
legend = [{"group": group, "colour": colour, "count": counts[group]}
          for group, colour in COLOURS.items()]

# Part 4: the Jinja template
page = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width">
  <title>Berlin blooms, step 1</title>
  <style>
    body { margin: 0; padding: 20px; font-family: Arial, sans-serif; color: #222; background: #fff; }
    h1 { margin: 0 0 4px; font-size: 24px; }
    p { margin: 0 0 12px; }
    main { display: flex; flex-wrap: wrap; gap: 24px; }
    svg { flex: 1 1 600px; min-width: 0; max-height: 80vh; }
    ul { list-style: none; margin: 0; padding: 0; line-height: 1.9; }
    li span { display: inline-block; width: 12px; height: 12px; margin-right: 8px; border-radius: 50%; }
    footer { margin-top: 12px; font-size: 13px; }
    .area { fill: #f3f5ea; stroke: #bfc6aa; stroke-width: 0.6; }
    .area:hover { fill: #dfe6c4; }
    circle { pointer-events: none; }
  </style>
</head>
<body>
  <h1>Residents with a migration background in Berlin, 2020</h1>
  <p>1 dot = 500 value. The position inside each area is random.</p>
  <main>
    <svg viewBox="0 0 {{ width }} {{ height }}" role="img" aria-label="Dot map of Berlin by origin region">
      {% for area in areas %}
      <polygon class="area" points="{% for x, y in area.points %}{{ x }},{{ y }} {% endfor %}">
        <title>{{ area.name }} ({{ area.district }})</title>
      </polygon>
      {% endfor %}
      {% for dot in circles %}
      <circle cx="{{ dot.x }}" cy="{{ dot.y }}" r="2.5" fill="{{ dot.colour }}"/>
      {% endfor %}
    </svg>
    <ul>
      {% for item in legend %}
      <li><span style="background: {{ item.colour }}"></span>{{ item.group }}: {{ item.count }} dots</li>
      {% endfor %}
    </ul>
  </main>
  <footer>
    Datenquelle: Amt für Statistik Berlin-Brandenburg – Einwohnerregisterstatistik (31.12.2020).
    Map: LOR Planungsräume, Senatsverwaltung für Stadtentwicklung und Umwelt Berlin,
    CC BY 3.0 DE, prepared by Max Friedrich Hartmann.
  </footer>
</body>
</html>"""

# Part 5: fill the template and save the page
template = Environment(autoescape=True, trim_blocks=True,
                       lstrip_blocks=True).from_string(page)
html = template.render(width=WIDTH, height=height, areas=areas,
                       circles=circles)
with open(FOLDER / "berlin_map.html", "w", encoding="utf-8") as f:
    f.write(html)
print(f"berlin_map.html written: {len(areas)} areas, {len(circles)} dots")
