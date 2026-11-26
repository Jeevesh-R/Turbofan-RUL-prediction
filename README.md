# NASA C-MAPSS Turbofan Remaining Useful Life Research

## Overview

This repository contains exploratory and baseline machine-learning work for predicting the Remaining Useful Life (RUL) of simulated turbofan engines using the NASA C-MAPSS datasets. The project is at the research stage: completed analyses are preserved, while subsequent condition-aware and nonlinear modelling work remains to be validated.

## Research motivation

Turbofan engine health monitoring aims to estimate how many operating cycles remain before failure. C-MAPSS provides multivariate run-to-failure trajectories from engine fleets together with operating settings and sensor measurements.

## Research question

How does operating-condition variability affect the accuracy of machine-learning-based RUL prediction, and can condition-aware preprocessing improve prediction?

FD001 is the initial baseline subset because it contains one operating condition and one fault mode. FD002-FD004 remain available for later comparisons involving multiple operating conditions and/or fault modes.

## NASA C-MAPSS background

Each data row is a snapshot for one engine at one cycle. Training trajectories continue until failure. Test trajectories end earlier, and `RUL_FD00x.txt` provides the true RUL for each test engine at its final observed test cycle. The measurements are noisy and include different operating settings that affect engine behavior.

The original description included with the data is retained in `data/raw/readme.txt`.

## Repository structure

```text
.
├── README.md
├── data/
│   ├── raw/
│   └── README.md
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   └── 02_baseline_models.ipynb
├── references/
│   └── damage propagation modeling.pdf
├── results/
├── src/
│   └── cmapps_utils.py
├── requirements.txt
└── .gitignore
```

## Python environment

From the repository root:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m jupyter notebook
```

The notebooks use pandas, NumPy, matplotlib, seaborn, scikit-learn, and Jupyter.

## Running the notebooks

Open the repository in Jupyter or VS Code and run the notebooks in order.

- `notebooks/01_data_exploration.ipynb`: loads FD001, derives targets, checks missing values and sensor variation, examines correlations, and visualizes trajectories.
- `notebooks/02_baseline_models.ipynb`: adds preprocessing, model validation, linear/Ridge baselines, visualizations, error analysis, and RUL-capping experiments.

The notebooks should resolve data files relative to the repository when run from the repository or notebooks directory.

## Current modelling approach

The baseline uses:

- Engine cycle and operating settings as inputs.
- Available nonconstant sensor measurements as inputs.
- Engine identifier `unit` as an identifier, not a model feature.
- RUL as the target.
- An engine-level `GroupShuffleSplit` validation strategy.
- Standardization fitted on training engines only inside a pipeline.
- Linear Regression and Ridge Regression (`alpha=1.0`) baselines.

The constant sensors 1, 5, 10, 16, 18, and 19 were excluded from the baseline because they had no effective variation in FD001. Sensor 6 was not excluded by the notebook, despite showing limited variation.

## Completed experiments

### FD001 exploration

- Loaded 100 training engines and 100 test engines.
- Found no missing values in the data loaded by the notebooks.
- Added training RUL as `max cycle for engine - current cycle`.
- Added `life_ratio` as `cycle / max cycle for engine`.
- Examined sensor variability and feature correlation with life ratio and RUL.
- Visualized degradation trajectories and sensor behavior.

### Linear Regression baseline

Using the engine-held-out validation split:

- Validation MAE: 24.50 cycles
- Validation RMSE: 31.27 cycles
- Validation R²: 0.773

At the official test endpoints:

- MAE: 25.71 cycles
- RMSE: 30.98 cycles
- Mean prediction bias: +16.20 cycles, indicating overprediction

### Ridge Regression baseline

Ridge used `alpha=1.0` and the same features and split:

- Validation MAE: 24.50 cycles
- Validation RMSE: 31.27 cycles
- Validation R²: 0.773
- Test-endpoint MAE: 25.71 cycles
- Test-endpoint RMSE: 30.98 cycles

The unregularized and Ridge baseline were effectively identical with this setting.

### RUL target-capping experiment

The comparison capped the training RUL target at 125 cycles:

- Capped-target validation MAE against capped RUL: 13.14 cycles
- Capped-target validation RMSE against capped RUL: 17.36 cycles
- Capped-target test-endpoint MAE against raw RUL: 17.67 cycles
- Capped-target test-endpoint RMSE against raw RUL: 22.44 cycles
- Capped-target test-endpoint mean bias: +1.59 cycles

These figures are preliminary and should not be generalized beyond the current FD001 experiment.

## Methodological limitations

- The notebook's validation metrics evaluate every held-out training cycle, while official test scoring is reported only at the final observed cycle.
- The linear and Ridge baselines are not the same as a time-series model.
- Ridge regularization has not been tuned.
- The test RUL values are used to create row-level test targets but must not be used for model fitting or model selection.
- Correlation is exploratory and does not establish causal relationships.
- The test set must remain outside model selection and hyperparameter tuning.
- FD002-FD004 are available but are not yet included in the condition-aware baseline work.
- Constant sensor exclusion was learned from the FD001 training data and may need to be reassessed per subset.

## Planned research directions

- Compare the 125-cycle capping rule using engine-level cross-validation.
- Extend validation to simulate predictions at several earlier test-cycle positions.
- Tune Ridge and compare regularization strengths.
- Evaluate nonlinear models and condition-aware preprocessing.
- Reproduce the analysis on FD002-FD004.
- Separate operating-condition clusters before fitting or include condition-aware features.
- Investigate temporal/windowed features and sequence models.
- Add baseline comparison and final result tables that are generated from code rather than manually copied.

## Reference

- A. Saxena, K. Goebel, D. Simon, and N. Eklund, "Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation," PHM08, 2008.

The supplied PDF is preserved in `references/damage propagation modeling.pdf`.
