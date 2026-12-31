# Berlin blooms 🌸
Our Variety is our Beauty, our strength!

Exactly like when you have a bouquet, the more types of flowers you have the more stunning and radiant it appears.
The flowery map shows the demographic change in numbers over the years 2013 - 2020, by representing the nationality origin groups. 

## Licence

- Code: MIT License (see `LICENSE`)
- Texts, graphics and visualisations: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- The map shapes and population data keep their own licences (see Data sources).

## Limitations
 
- The German flowers for 2014 to 2019 are **not measured values**: the map removes 13 flowers per year between the 2013 and 2020 figures.
- Flowers of residents with a migration background are only added. If a group shrinks in a district, its flowers stay there.
- Rounding to whole flowers hides changes smaller than 1,000 people.
- The groups describe origin areas as recorded in the population register, not ethnicity or identity.
- Groups are told apart by colour only.
 
## Run it
 
Python 3 and an internet connection (p5.js and Plotly load from a CDN) are needed.
 
```bash
pip install pandas geopandas jinja2 plotly jupyter
python map.py
```
 
Then open `index.html`. To rebuild `data/dots.csv`, put the source files into `data/` and run the two notebook cells that write `dots.csv`.

## The data representation method:

**1 flower = 1000 people.** Each colour stands for one origin group. A flower is placed in the correct district, but its position inside the district is random.
The calculation of the german groups is simplified as the german group doesn't have a column in the data file. The values are estimated between the two years 2013 and 2020 thorugh substraction of foriegn residents from migrant total nubmers, find the difference and substract the number from the german citizin group. For gradual representation the difference between 2013 and 2020 was simply divided between years. 

### What you see

- The blue flowers bloom first. The flowers of the other groups then appear for 2013.
- From 2014 to 2020, new flowers open for each year of growth and the legend counts update.
- The last year stays on screen for a moment, then the animation starts again.
- **Demographic Data** opens a page for each year demographic simple representation with the Plotly bar charts behind the map.
- the representation of groups followed the declared national flowers' colors of each Former-/ country. This representation may or may not please many viewers. However, Because the entries of data are grouped by historical states, I found myself compelled to go and search for the historical national flower of the region formerly declared once as one state, except for the arab group, I found myself here an ambassador for my group and did my own search to find a representing flower.

| Colour | Group in the legend | inspired the color |
|---|---|---|
| Blue | Germans | Corn Flower |
| Pink | Turkish | Tulip |
| Dark red | Polish | Red Poppy |
| Mauve | Former Yugoslavia countries | Lily of the Vally | 
| Red | Former Soviet Union countries | Red Carnation |
| Yellow | Arab | Arabic Jasmin |
| Navy | European countries (EU without Poland) | The european Union Flag |
| Orange | Other | Dandelion (very wide-spread) | 
| Grey | Not assigned | None |

## View it

Open [berlin-blueht.vercel.app/](berlin-blueht.vercel.app/) to view the website.
or git clone the repo and open `index.html` in a current browser. -- An internet connection is needed, because p5.js is loaded from a CDN.--

## Files

| File | Purpose |
|---|---|
| `data_show.ipynb` | Data exploration and processing: loading the yearly files, grouping by origin, charts, preparing the dots |
| `map.py` | Builds `index.html` from the district shapes and the prepared dots, using a Jinja template |
| `index.html` | The generated flower map |
| `berlin_data.html` | The generated bar charts |

The notebook is a working notebook that records the exploration, so not every cell is meant to be run from top to bottom. it also needs the yearly source files and uses `plotly` and `geopandas`.

## Built with

Python, pandas, GeoPandas, Plotly, Jinja, SVG, JavaScript and p5.js 2.

## Authorship

- **Data processing:** the foundational data processing is my own work.
- **Flower animation:** written with the help of [Claude Code](https://www.anthropic.com/claude-code).

## Data sources

- Amt für Statistik Berlin-Brandenburg - Einwohnerregisterstatistik (31.12.2013 to 31.12.2020)
- Files used: 
EWR_Ortsteile_2013-12-31.csv
EWR_Ortsteile_2020-12-31.xls
EWRMIGRA201312H_Matrix.csv to EWRMIGRA201912H_Matrix.csv
EWRMIGRA202012H_Matrix.xls
- Map: LOR Planungsräume (merged into districts), Senatsverwaltung für Stadtentwicklung und Umwelt Berlin.
