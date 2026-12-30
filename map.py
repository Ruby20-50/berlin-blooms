# Berlin blooms, step 1: the Berlin map with plain dots, made with Jinja
#
# It writes index.html next to this file. Open that with a double-click.

import json
import math
from pathlib import Path

import pandas as pd
from jinja2 import Environment

FOLDER = Path(__file__).parent
WIDTH = 1000
MARGIN = 10
SECONDS = 10    # time per year: 150 = 2.5 minutes

COLOURS = {
    "D": "#257de0",
    "T": "#EC74B0",
    "Y": "#B784A7",
    "P": "#7F2F2A",
    "S": "#D62828",
    "E": "#0B1F5C",
    "A": "#F2CC0C",
    "O": "#F28C28",
    "N": "#B0B0B0",
}

# Part 1: read the shapes of the areas and the prepared dots
with open(FOLDER / "data" / "bezirke_12.geojson", encoding="utf-8") as f:
    
    shapes = json.load(f)["features"]

# a district can have several pieces: make one feature per piece
features = []
for shape in shapes:
    geometry = shape["geometry"]
    parts = geometry["coordinates"]
    if geometry["type"] == "Polygon":
        parts = [parts]
    for part in parts:
        features.append({"properties": shape["properties"],
                         "geometry": {"coordinates": part}})
        
dots = pd.read_csv(FOLDER / "data" / "dots.csv", dtype={"raumid": str})
dots["year"] = 2000 + dots["year"] % 100    # 13 and 2013 both become 2013
dots = dots.sample(frac=1, random_state=1)   # mix the drawing order
years = sorted(int(year) for year in dots["year"].unique())   # from ALL dots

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
    "district": feature["properties"]["BEZIRK"],
    "points": [to_page(lon, lat)
               for lon, lat in feature["geometry"]["coordinates"][0]],
} for feature in features]

circles = []
for dot in dots.itertuples():
    x, y = to_page(dot.lon, dot.lat)
    circles.append({"x": x, "y": y, "colour": COLOURS[dot.group], "year": int(dot.year), "group": dot.group})

NAMES = {
    "D": "Germans",
    "T": "Turkish",
    "P": "Polish",
    "Y": "Former Yugoslavia countries",
    "S": "Former Soviet Union countries",
    "A": "Arab",
    "E": "European countries",
    "O": "Other",
    "N": "Not assigned",
}

legends = [{"code": code, "group": name, "colour": COLOURS[code]}
           for code, name in NAMES.items() if code in set(dots["group"])]

# Part 4: the Jinja template
page = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width">
  <title>Berlin blooms</title>
  <style>
    body { margin: 0; padding: 20px; font-family: Arial, sans-serif; color: #222; background: #fff; }
    h1 { margin: 0 0 4px; font-size: 24px; }
    p { margin: 0 0 12px; }
    main { display: flex; flex-wrap: wrap; gap: 24px; align-items: flex-start; }
    #map { position: relative; flex: 1 1 600px; min-width: 0; max-width: calc(80vh * {{ width / height }}); }
    #map svg { display: block; width: 100%; }
    #map canvas { position: absolute; top: 0; left: 0; width: 100% !important; height: 100% !important; pointer-events: none; }
    ul { list-style: none; margin: 0; padding: 0; line-height: 1.9; }
    li svg { width: 16px; height: 16px; margin-right: 8px; vertical-align: middle; }
    footer { margin-top: 12px; font-size: 13px; }
    .area { fill: #f3f5ea; stroke: #bfc6aa; stroke-width: 0.6; }
    .area:hover { fill: #dfe6c4; }
  </style>
</head>
<body>
  <h1>Berlin blooms, map of residents in <span id="year"></span></h1>
  <p>1 flower = 1000 people. The position inside each district is random.</p>
  <main>
    <div id="map">
      <svg viewBox="0 0 {{ width }} {{ height }}" role="img" aria-label="Flower map of Berlin">
        {% for area in areas %}
        <polygon class="area" points="{% for x, y in area.points %}{{ x }},{{ y }} {% endfor %}">
          <title>{{ area.district }}</title>
        </polygon>
        {% endfor %}
      </svg>
    </div>
    <ul>
      {% for item in legends %}
      <li><svg viewBox="-7 -7 14 14">
        {% for turn in range(5) %}<ellipse cx="3" cy="0" rx="3" ry="2" fill="{{ item.colour }}" transform="rotate({{ turn * 72 }})"/>{% endfor %}
        <circle r="1.25" fill="#ffe066"/>
      </svg>{{ item.group }}: <b id="count-{{ item.code }}">0</b> flowers</li>
      {% endfor %}
    </ul>
  </main>
  <a class="button" href="berlin_data.html">Show data</a>
  <footer>
    Datenquelle: Amt für Statistik Berlin-Brandenburg – Einwohnerregisterstatistik (31.12.2013–31.12.2020).
    Map: LOR Planungsräume (merged into districts), Senatsverwaltung für Stadtentwicklung und Umwelt Berlin, CC BY 3.0 DE, prepared by Max Friedrich Hartmann.
  </footer>

  <script src="https://cdn.jsdelivr.net/npm/p5@2/lib/p5.min.js"></script>
  <script>
    const years = {{ years }};
    const GERMAN_STEP = 13;    // Germans lost per year
    const GERMAN_END = 2425;   // Germans in the last year
    const counts = {};         // visible flowers per group

    let flowers, germans;
    let growing = [];          // flowers that are still opening
    let germanLayer, otherLayer;
    let redrawGermans = false;

    // one dictionary from Python = one flower
    class Flower {
      constructor(dot) {
        this.x = dot.x;
        this.y = dot.y;
        this.colour = dot.colour;
        this.group = dot.group;
        this.year = dot.year;
        this.angle = random(TWO_PI);   // every flower is turned differently
        this.visible = false;
        this.wait = 0;                 // frames until it starts to open
        this.size = 0;                 // 0 = closed, 1 = fully open
      }

      layer() {
        return this.group === "D" ? germanLayer : otherLayer;
      }

      isOpen() {
        return this.size >= 1;
      }

      grow() {
        if (this.wait > 0) {
          this.wait -= 1;
        } else {
          this.size = min(1, this.size + 0.05);
        }
      }

      draw() {
        if (this.size === 0) return;
        const g = this.layer();
        g.push();
        g.translate(this.x, this.y);
        g.rotate(this.angle);
        g.scale(this.size);
        g.fill(this.colour);
        for (let i = 0; i < 5; i++) {
          g.ellipse(3, 0, 6, 4);         // one petal
          g.rotate(TWO_PI / 5);
        }
        g.fill("#ffe066");
        g.circle(0, 0, 2.5);             // centre
        g.pop();
      }
    }

    function count(flower, change) {
      counts[flower.group] = (counts[flower.group] || 0) + change;
      document.getElementById("count-" + flower.group).textContent = counts[flower.group];
    }

    function show(flower, wait = 0) {
      if (flower.visible) return;
      flower.visible = true;
      flower.size = 0;
      flower.wait = wait;
      growing.push(flower);
      count(flower, 1);
    }

    function hide(flower) {
      if (!flower.visible) return;
      flower.visible = false;
      growing = growing.filter(other => other !== flower);
      redrawGermans = true;          // only Germans are ever removed
      count(flower, -1);
    }

    function setup() {
      createCanvas({{ width }}, {{ height }}).parent("map");
      germanLayer = createGraphics(width, height);
      otherLayer = createGraphics(width, height);
      germanLayer.noStroke();
      otherLayer.noStroke();
      flowers = {{ circles | tojson }}.map(dot => new Flower(dot));
      germans = flowers.filter(f => f.group === "D");
      germans.forEach(f => show(f, random(90)));   // the blue flowers bloom first
      showYear(0);
    }

    function draw() {
      if (redrawGermans) {
        germanLayer.clear();
        germans.filter(f => f.visible).forEach(f => f.draw());
        redrawGermans = false;
      }
      for (const flower of growing) {
        flower.grow();
        flower.draw();
      }
      growing = growing.filter(f => !f.isOpen());
      clear();
      image(germanLayer, 0, 0);
      image(otherLayer, 0, 0);         // all other groups lie on top of the blue
    }

    function germansIn(index) {
      if (index === 0) return germans.length;
      if (index === years.length - 1) return GERMAN_END;
      return germans.length - GERMAN_STEP * index;
    }

    function showYear(index) {
      const year = years[index];
      document.getElementById("year").textContent = year;

      // Germans to take away, then the new flowers of this year
      const before = index === 0 ? germans.length : germansIn(index - 1);
      const removed = germans.slice(germansIn(index), before);
      const added = flowers.filter(f => f.group !== "D" && f.year === year);

      // spread each group's changes over the whole year, in random order
      const groups = Object.groupBy(removed.concat(added), f => f.group);
      const changes = Object.values(groups)
        .flatMap(list => list.map((flower, i) => ({ flower, time: (i + Math.random()) / list.length })))
        .sort((a, b) => a.time - b.time)
        .map(item => item.flower);

      const duration = index === 0 ? 60 : {{ seconds }};   // 2013 gets 60 seconds
      const start = performance.now();
      let done = 0;

      function step(now) {
        const share = Math.min((now - start) / (duration * 1000), 1);
        while (done < Math.floor(share * changes.length)) {
          const flower = changes[done];
          if (flower.group === "D") hide(flower);
          else show(flower);
          done++;
        }
        if (share < 1) {
          requestAnimationFrame(step);
        } else if (index < years.length - 1) {
          setTimeout(() => showYear(index + 1), 5000);   // 5 seconds to look at the full year
        } else {
          setTimeout(restart, 45000);   // 45 seconds on 2020, then start again
        }
      }
      requestAnimationFrame(step);
    }

    // back to the start: only the Germans on the map
    function restart() {
      flowers.filter(f => f.group !== "D").forEach(f => {
        if (f.visible) count(f, -1);
        f.visible = false;
      });
      growing = [];
      otherLayer.clear();
      germans.forEach(f => show(f, random(90)));
      showYear(0);
    }
  </script>
</body>
</html>"""

# Part 5: fill the template and save the page
template = Environment(autoescape=True, trim_blocks=True,
                       lstrip_blocks=True).from_string(page)
html = template.render(width=WIDTH, height=height, areas=areas,
                       circles=circles, legends=legends, years=years, seconds=SECONDS)
with open(FOLDER / "index.html", "w", encoding="utf-8") as f:
    f.write(html)
print(f"index.html written: {len(areas)} areas, {len(circles)} flowers")