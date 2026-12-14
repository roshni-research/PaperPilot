# SolarSense - Solar Power Generation Forecasting

**SolarSense** is a machine learning forecasting and analytics prototype that predicts solar power generation using time-aligned plant generation and weather-sensor data.

It compares regression baselines and tree-based ensemble models using **chronological train/validation/test splits**, highlights **irradiation** as a top predictive feature, and provides an interactive **Streamlit** dashboard.

**Research prototype notice:** This project was developed and evaluated using the Kaggle Solar Power Generation Data dataset for forecasting and analytics demonstration. It is not validated for live grid dispatch or safety-critical control.

## Features
- **Chronological data preparation** combining generation and weather-sensor records without random shuffle leakage.
- **Feature engineering** with **33 engineered features** (including irradiation as a top predictive feature).
- **Multi-model comparison** across persistence, linear, and ensemble regressors.
- **Interactive Streamlit dashboard** (`app.py`), visual charts (`reports/figures`), and project report (`reports/SolarSense_Report.pdf`).

## Dataset
- **Source:** [Solar Power Generation Data (Kaggle)](https://www.kaggle.com/datasets/anikannal/solar-power-generation-data)
- **Aligned Records (Plant 1):** **3,157** rows (**107** missing 15-minute intervals between `2020-05-15` and `2020-06-17`).
- **Chronological Splits:** **2,209** train rows, **474** validation rows, and **474** test rows.

The raw dataset is not redistributed in this repository; please download it from the original source and follow its terms.

## Model and Evaluation
Models were evaluated on held-out chronological splits using **MAE**, **RMSE**, and **$R^2$**:

| Model | Test MAE | Test RMSE | Test $R^2$ |
|---|---:|---:|---:|
| **Ridge Regression (`ridge_baseline`)** | **314.35** | **561.61** | **0.9953** |
| **Random Forest (`random_forest`)** | **233.07** | **497.71** | **0.9963** |
| **Gradient Boosting (`gradient_boosting`)** | **241.15** | **486.07** | **0.9965** |

*(Also benchmarked alongside a `persistence_lag1` baseline.)*

**Important:** These results reflect historical Plant 1 15-minute intervals with missing sensor slots and should be independently reproduced across additional plants or weather regimes before operational use.

## Installation
The application was tested locally on Windows.

1. Open **Command Prompt** in the project folder.
2. Install dependencies:
   `python -m pip install -r requirements.txt`
3. Run data preparation, feature engineering, training, and evaluation:
   `python src/data_prep.py`
   `python src/features.py`
   `python src/train.py`
   `python src/evaluate.py`
4. Run the **Streamlit** application:
   `python -m streamlit run app.py`

## Project Structure
```
SolarSense/
|-- app.py
|-- requirements.txt
|-- README.md
|-- src/
|   |-- data_prep.py
|   |-- features.py
|   |-- train.py
|   |-- evaluate.py
|-- reports/
|   |-- SolarSense_Report.pdf
|   |-- figures/
```

## Limitations and Future Improvements
- Handle missing 15-minute intervals with explicit imputation or gap-aware modeling experiments.
- Evaluate generalization across additional solar plants and seasonal conditions.
- Add multi-step forecast horizon comparisons and automated unit tests for feature pipelines.
- Inspect error residuals during rapid cloud or irradiation transitions.

## Acknowledgements
- **Kaggle Solar Power Generation Data** dataset contributors.
- **scikit-learn**, **pandas**, **NumPy**, **Streamlit**, and **FPDF2**.
