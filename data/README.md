# C-MAPSS data

This directory contains the raw NASA C-MAPSS / damage-propagation simulation files used in this study.

## Repository layout

- `raw/` contains the original, unmodified text files.
- `raw/readme.txt` is the original dataset description included with the files.

Do not overwrite or modify files in `raw/`. Add derived datasets or processed tables to a separate processed directory during future work.

## Available subsets

The repository includes all available subsets FD001-FD004.

| Subset | Training engines | Test engines | Operating conditions | Fault modes |
|---|---:|---:|---:|---|
| FD001 | 100 | 100 | 1 | 1 |
| FD002 | 260 | 259 | 6 | 1 |
| FD003 | 100 | 100 | 1 | 2 |
| FD004 | 248 | 249 | 6 | 2 |

The FD003 condition value in the original source description is one sea-level condition; the table should be interpreted using that source description rather than the original numeric count in `readme.txt`.

## Files

- `train_FD00x.txt`: run-to-failure sensor trajectories for training engines.
- `test_FD00x.txt`: test trajectories ending before failure.
- `RUL_FD00x.txt`: one true RUL value for each test engine.
- `readme.txt`: original description supplied with the dataset files.

## Columns

Each row represents one engine cycle and contains 26 space-separated values:

1. Engine unit number
2. Cycle
3. Operational setting 1
4. Operational setting 2
5. Operational setting 3
6-26. Sensor measurements 1-21

## Training target

For a complete training engine trajectory, row-level RUL can be calculated as:

`RUL = maximum cycle for that engine - current cycle`

This is only derivable for training trajectories. For test trajectories, the one RUL value supplied by `RUL_FD00x.txt` corresponds to the final observed test cycle.

## Provenance

The original source description cites A. Saxena, K. Goebel, D. Simon, and N. Eklund, *Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation*, PHM08, 2008. This repository does not add claims beyond the source files and reference supplied here.
