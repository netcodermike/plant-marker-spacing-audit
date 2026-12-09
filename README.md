# Plant Marker Spacing Audit

Find pairs of synthetic garden markers whose separation is below a supplied clearance.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON. Add `--by-marker` to rank affected markers in the text report.

## Input and interpretation

Set a positive `clearance_m` and list up to 500 `markers`. Each needs a unique `id` and
planar `x_m` and `y_m` coordinates. All coordinates and clearance are in meters with millimeter
resolution. Negative coordinates are accepted.

The audit checks straight-line gaps between marker centers. Pairs exactly at the clearance pass.
It compares squared distances as integers and then reports distance and shortfall in meters.
The complete report is sorted by increasing distance, then by marker ID.

The marker ranking counts the below-clearance partners for each affected marker and lists its
closest partner. It sorts the busiest markers first, then by closest distance and ID. This view
helps identify which markers may resolve several spacing issues if moved. JSON includes this
ranking in `by_marker`.
