# New Assiut Water Simulation

Hybrid simulation model of water supply interruptions in New Assiut City
(BAS221 Modeling & Simulation project).

New Assiut City is supplied from a treatment plant through trunk mains into
storage tanks and out to 50 districts. When a trunk main breaks or the plant
loses power, districts lose pressure and then water. The model couples four
layers - hydraulics (EPANET through WNTR), pressure-driven demand, failure
and repair, and agents (households, crews, tankers) - followed by a decision
layer: sensitivity, budget-constrained optimization, and a statistical
comparison against a hydraulic-only baseline.

The model answers: which districts lose water, when, for how long, and what
it costs to reduce that.

## Repository layout

- `config/` - every number in the model (network, districts, demand,
  failures, agents, scenarios, seeds, calibration, sensitivity,
  optimization bounds, assumptions). No numeric literals in code.
- `data/raw/` - GeoJSON source data, committed. DEM tiles are not committed.
  Read-only: data lands here only through the project Drive folder, never by
  hand-editing a file in the repository.
- `data/processed/` - nodes.csv, districts.csv, network.json,
  demand_profile.csv, street_graph.graphml, distance_matrix.csv.
- `data/incidents/` - documented incident records.
- `src/naw/` - io, hydraulics, demand, failures, agents, engine,
  calibration, sensitivity, optimize, stats, viz.
- `scripts/` - thin entry points, no logic.
- `tests/` - one test file per stage.
- `outputs/runs/<run_id>/` - per-run artefacts, never committed.
  `outputs/figures/` and `outputs/tables/` hold the small summaries the
  report cites.
- `docs/` - data_dictionary, assumptions_log, decisions, open_items.

## Branch and review rules

- `main` is protected: nobody pushes to it directly, including the person
  who set the repo up. Every change arrives through a pull request.
- One branch per task: `task/1-data`, `task/2-hydraulics`, `task/3-demand`,
  `task/4-failures`, `task/5-engine`, `task/6-agents`,
  `task/7-verification`, `task/8-analysis`.
- Every pull request names the task number, and the reviewer is a member of
  another task.
- `config/` and `data/raw/` need two approvals: a silent config change
  invalidates every earlier run.
- `outputs/runs/` is never committed.
- Commit messages: `task N: what changed`. No commit mixes two tasks.

## Rules that apply to every task

- No invented data. A value that is not in `data/` or in the source list is
  a declared assumption in `config/assumptions.yaml`.
- No expected results in code, comments or documents. The model computes;
  it does not confirm a number someone wrote first.
- Every run is reproducible from a config file plus a seed.
- English everywhere in the repository: code, comments, commits, figures.
- Every figure and table in the report names the run folder it came from.
