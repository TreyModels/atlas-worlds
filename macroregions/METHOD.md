# Regional state sizes from 300 BCE

This is a spatial pilot initialized once from historical data. Later states and years are simulated. The historical source is Seshat's [Cliopatria v0.0.1](https://zenodo.org/records/13363121). Download the release and extract cliopatria.geojson from its inner ZIP. The coast and Europe mask use Natural Earth 1:110m. Present coastlines and the modern Europe classification approximate the physical reporting region. The starting map has substantial gaps in both regions.

## Reproduction

Run `python run.py /path/to/cliopatria.geojson` and then `python summarize.py` in this directory. Requires numpy, shapely 2, pyproj, matplotlib and pandas. The coastline is read from the adjacent research package. The GeoJSON reader expects the released file's layout (one feature per line). The primary simulation uses seeds 1 through 24 in each region.

## Regions, dates and area

Europe is European land within 12°W–42°E and 34–72°N, including European Thrace. East Asia is land within 98–146°E and 20–52°N. These are study windows, not complete continental definitions. Simulation extends into a surrounding belt (Europe 15°W–49°E, 26–73°N; East Asia 92–150°E, 16–57°N). A polity counts in a region if it controls any positive land area there, even if chiefly outside. Equal-area EPSG:6933 grid squares are 1,000 km²; coastal and edge footprints are clipped, and slivers of domain land smaller than 1 km² are removed. Only in-region land contributes to the reported regional sizes. The domain column also counts land in the surrounding belt but can truncate a state at the outer boundary. Year 0 in astronomical notation denotes 1 BCE. Exactly 2,000 elapsed years from 300 BCE ends in 1701 CE.

## Initialization and coverage

Only individual dated polity features and identifiable ruler territories are assigned. Umbrella boundaries, cultural-group entries and collective Greek and Etruscan territory are excluded. Ruler labels used for Hellenistic states are listed in the script. The Antigonus entry in this time slice is excluded. Smaller source polygons take precedence when polygons overlap. Within a cell, a point on its land selects the initial polity, so small or narrow polities can disappear. Source labels (including disputed early entities) are not independently verified. Unknown land initially has no modeled state. It can later acquire one by expansion or spontaneous formation. This choice conflates gaps in historical coverage with open space; it can substantially influence the result.

## Simulation rules

The previous cascade implementation enumerated all combinations of twelve districts and cannot be transferred directly to thousands of cells. This pilot uses a simpler model on the fine grid. Every five years each land cell samples one orthogonal neighboring grid position. A neighboring state may acquire it; a larger state's area raises its chance modestly and surrounding cells of the incumbent reduce that chance. Unassigned land is easier to enter. Each step, a state larger than 60,000 km² has a 0.4% chance of secession. Two sampled cells define the division. Unassigned cells have a 0.0015% chance per step of forming a new local state. Transfers are applied together, followed by secessions and new formations. Parameters are shared across regions and uncalibrated. No imposed historical endpoint, scripted Qin or Roman victory, fiscal stock, recognition bonus, maritime transport network, or frontier-pressure treatment is used. Coastal cells can include multiple pieces of land. Disconnected holdings can share a government; secessions use grid distance. Historical names identify initial simulation lineages and do not attest later historical continuity.

## Files

- start.png and starting-polities.csv show the opening setup.
- histories.png and ensemble.csv summarize all 24 draws per region.
- trajectories.csv records counts, largest polity, assigned and unassigned area every five years.
- polities.csv records every individual state footprint in and around the region every 25 years.
- summarize.py checks that those individual areas reproduce the counts and largest-state values.
