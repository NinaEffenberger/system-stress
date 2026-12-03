# Central European grid stress tests and Dunkelflaute analysis under climate change

Assessing climate resilience in modern power systems is difficult: messy historical grid data needs to be combined with high-dimensional, uncertain weather and climate data. Yet, understanding compound weather risks is critical and actionable workflows exist to stress-test infrastructure.

This repository demonstrates a practical, analytical pipeline at the climate–energy nexus. Using Central Europe (Germany, France, Switzerland, Austria) as a case study, it bridges weather and power system modeling to quantify how weather can strain highly-renewable grids.

## Key findings
* Between 2016 and 2019, hourly residual load peaked at ~200 GW in January 2017, where combined wind and solar generation across the four countries collapsed to around only 1% of demand (2.3 GW vs. 202.5 GW load). The most severe 7-day stress window (also in January 2017) accumulated nearly 30 TWh of residual load (the remaining electricity demand that cannot be met by wind and solar generation). For comparison: this is roughly half of Switzerland's entire annual electricity consumption ([BFE / energeia plus, 2026](https://energeiaplus.com/2026/02/06/elektrizitaetsbilanz-der-schweiz-2025-stromverbrauch-gestiegen/?translateto=en)).

![Extreme load event.](figures/01_load.png)

* A closer look at the underlying weather patterns reveals the meteorological driver behind this extreme: a persistent blocking high-pressure system settled over Central Europe throughout the week. By flattening pressure gradients, it suppressed regional wind speeds while clear skies caused pronounced surface cooling.  Such compound cold-and-windless events are often called *Dunkelflaute*, and this specific one is well-reported in newspapers (e.g. [spiegel.de](https://www.spiegel.de/wirtschaft/soziales/oekostrom-knapp-panikmache-mit-der-dunkelflaute-a-1133450.html)).

![Meteorological pattern behind the Dunkelflaute.](figures/02_high_pressure.png)

---

## Analytical Pipeline

### Phase 1: Empirical Stress & Weather Attribution *(Completed)*
- **01 — Extremes in ENTSO-E:** [HTML Report (No Code)](https://htmlpreview.github.io/?https://github.com/NinaEffenberger/system-stress/blob/main/reports/01_extremes_in_entso_e.html) · [Jupyter Notebook (Code)](https://github.com/NinaEffenberger/system-stress/blob/main/notebooks/01_extremes_in_entso_e.ipynb) — Identifies historical load, renewable generation, and residual load extremes across Central Europe using ENTSO-E Transparency data.
- **02 — Weather Context:** [HTML Report (No Code)](https://htmlpreview.github.io/?https://github.com/NinaEffenberger/system-stress/blob/main/reports/02_weather_context.html) · [Jupyter Notebook (Code)](https://github.com/NinaEffenberger/system-stress/blob/main/notebooks/02_weather_context.ipynb) — Links peak grid stress events to synoptic weather regimes and Dunkelflaute episodes using ERA5 reanalysis data.

### Phase 2: Climate Projections & Power Flow Simulation *(Upcoming)*
* **`03_climate_analogues.ipynb`** — Identifies historical and future analogues of energy system critical meteorological events in CMIP6 / CORDEX projections. 
* **`04_pypsa_stress_test.ipynb`** — Quantifies system stress in **PyPSA**.


## Related work
There is a growing body of research on how weather extremes and climate change affect renewable power systems, particularly around atmospheric blocking and Dunkelflauten. The goal here is to take some of the core ideas and turn them into clean, readable notebooks that anyone can run and adapt.

* On the difficulty of connecting climate modeling with energy systems: [Craig et al., 2022](https://www.sciencedirect.com/science/article/pii/S2542435122002379)
* Weather conditions during Dunkelflaute events: [Mockert et al., 2023](https://rmets.onlinelibrary.wiley.com/doi/abs/10.1002/met.2141)
* Using shadow prices as a joint metric to identify climate-energy extremes: [Grochowicz et al., 2024](https://iopscience.iop.org/article/10.1088/1748-9326/ad374a/meta), [Grochowicz et al., 2026](https://www.nature.com/articles/s41893-026-01897-6)


## Data
* **Power System Data:** Hourly electricity load, wind, and solar generation for Germany, France, Switzerland, and Austria (2016–2019) from [Open Power System Data (OPSD)](https://open-power-system-data.org/) (compiled from ENTSO-E Transparency data, originally distributed with PyPSA examples).
* **Weather Reanalysis Data:** Surface temperature, 10 m wind components, and mean sea level pressure from [ERA5](https://cds.climate.copernicus.eu/), provided by the Copernicus Climate Data Store (CDS).

*Note: Raw and processed datasets are excluded from Git due to file size. An archive of all processed inputs required to run the notebooks will be uploaded to Zenodo shortly (preprocessing scripts are already available in `src/`).*
## Repository Structure

```text
system-stress/
├── notebooks/                   # Executable Jupyter notebooks
│   ├── 01_extremes_in_entso_e.ipynb
│   └── 02_weather_context.ipynb
├── reports/                     # Static reports exported via nbconvert
├── data/                        # Local data. Will be uploaded to Zenodo
├── figures/                     # Plots for README
├── src/                         # Data preprocessing for Jupyter notebooks
├── environment.yml              # Conda environment specification
└── README.md
```

## Installation 

This project uses Conda to manage dependencies.

### Create repo and activate environment

```bash
# Clone the repository
git clone https://github.com/NinaEffenberger/system-stress
cd system-stress

# Create the Conda environment 
conda env create -f environment.yml

# Activate the environment
conda activate climate-energy-stress
```

### Running the notebooks
All analysis notebooks are located in `notebooks/`. To reproduce the results, place the required input files in `data/` (see the [Data](#data) section for open-source download links and preprocessing scripts in `src/`).
