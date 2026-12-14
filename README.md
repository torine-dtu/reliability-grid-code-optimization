# reliability-grid-code-optimization

Code for data preparation and analysis, distribution fitting, optimization, sensitivity analysis, and plotting for project titled "Refinement of Reliability Grid Codes in the Provision of Ancillary Services" 2026, submitted to IEEE Transactions on Power Systems.

## Overview

This repository contains research code for modeling reserve procurement under uncertain availability from electric vehicles (EVs), wind generation, and conventional generation. It includes Weibull fitting utilities, in-sample and out-of-sample scenario generation, a Gurobi optimization model, and IEEE-style plotting helpers.

## Repository contents

- `src/fitting_weibull.py` fits truncated Weibull distributions to hourly EV or wind data and computes Kolmogorov-Smirnov statistics.
- `src/scenario_generation.py` creates hourly in-sample and out-of-sample EV and wind scenarios, as well as conventional-generator scenarios.
- `src/generator_class.py` defines generator classes and stores hourly distribution parameters, costs, and scenarios.
- `src/gurobi_pwl_mccormick.py` defines the optimization inputs, reserve procurement model, and result accessors.
- `src/config_optimization.py` configures the generators, scenarios, and model settings used by the experiment.
- `src/optimal_static.py` runs the configured static optimization experiment.
- `src/IEEE_plotting_functions.py` provides plot styling, figure sizing, and saving helpers.
- `src/output/EV_fits.json` and `src/output/wind_fits.json` contain the hourly fit parameters used by the model.
- `full_mathematical_formulation.md` gives the optimization formulation; `Online_appendix.pdf` contains the paper's online appendix.
- `Data/` contains local CSV and Excel input data in this working copy. These files are not tracked in Git, so they will not be available in a fresh clone.

`src/main.py` is currently a placeholder and does not run the optimization workflow.

## Setup

The root `pyproject.toml` lists the Python dependencies; the project uses `uv` and requires Python 3.14 or newer according to that manifest:

```bash
uv sync
```

The optimization model depends on Gurobi (`gurobipy`) and requires a working Gurobi installation/license.

## Running the optimization

The experiment is configured in `src/config_optimization.py` and launched by `src/optimal_static.py`. The scripts rely on local input data and relative file paths. Before running them, ensure the expected data files are present and update the paths for your platform and directory layout: some current paths use lowercase `data` and Windows-style backslashes, whereas the data folder in this working copy is named `Data`.

The fitting and scenario-generation modules are utilities for the workflow; they are not currently wired into a single command-line pipeline.

## Contact

torhe@dtu.dk