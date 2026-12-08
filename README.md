
# RecoverIQ

### Clearer Insights. Smarter Recovery.

RecoverIQ is an intelligent web application designed to support data-driven phosphorus recovery from wastewater treatment facilities. It integrates historical reactor performance data, machine learning, interactive visualization, and scenario-based prediction within a Django web application.

Developed for INFO 490 — Project 2: Intelligent Web Application, University of Illinois Urbana-Champaign.

## Live Application

https://rishabhpuri70.pythonanywhere.com/

The dashboard, historical performance visualizations, What-If Simulator, and yield prediction are publicly accessible without an account. User authentication is required to save scenarios and access personal scenario history.

## Problem Statement

Struvite precipitation enables wastewater treatment facilities to recover phosphorus as a valuable resource. However, reactor performance depends on multiple interacting operating conditions, making it difficult to anticipate the consequences of operational changes.

RecoverIQ provides a centralized platform for exploring historical performance, estimating phosphorus conversion under alternative operating conditions, and understanding struvite recovery performance.

The intended users include wastewater treatment operators, environmental engineers, researchers, and resource recovery specialists.

## Core Features

### 1. Performance Dashboard

- Historical reactor performance visualization.
- Phosphorus conversion and struvite yield monitoring.
- Database-driven reactor observations.
- Access to recent saved scenarios for authenticated users.

### 2. What-If Simulator

Users can explore predicted phosphorus conversion under alternative operating conditions.

Available scenario inputs include:

- Magnesium chloride dosing flow (L/min).
- Sodium hydroxide dosing flow (L/min).
- Recycle flow (L/min).
- Feed orthophosphate concentration (mg P/L).
- Temperature (°C).

Four inputs directly influence the machine learning prediction: magnesium chloride dosing, sodium hydroxide dosing, feed orthophosphate concentration, and temperature.

Recycle flow is recorded but does not currently influence the prediction. Other model features are populated from a fixed historical reference observation.

The simulator provides:

- Predicted phosphorus conversion.
- Baseline phosphorus conversion.
- Difference from baseline in percentage points.
- Historical training-range validation.
- Physical consistency checks.
- Validation of predicted conversion values.

### 3. Struvite Yield Prediction

A separate XGBoost model estimates struvite yield using historical reactor features.

This feature complements the phosphorus conversion simulator by providing information about recovery performance.

The current yield prediction uses a fixed historical reference input and is independent of the adjustable What-If Simulator inputs.

### 4. User Authentication and Scenario Management

- Public access to the dashboard and prediction tools.
- Guest predictions without saving scenarios to the database.
- Authenticated scenario creation and storage.
- User-specific scenario history.
- Protection against unauthorized access to other users' scenarios.

### 5. Application Programming Interface (API)

RecoverIQ includes an authenticated reactor summary API that returns structured JSON containing reactor counts, observation counts, average phosphorus conversion, and average struvite yield.

## Machine Learning Integration

RecoverIQ integrates two independently developed supervised machine learning models.

| Model | Prediction Target | Test R² | RMSE (percentage points) | MAE (percentage points) |
|---|---|---:|---:|---:|
| Ridge Regression | Phosphorus conversion | 0.832 | 3.57 | 2.83 |
| XGBoost | Struvite yield | 0.878 | 7.60 | 5.47 |

These metrics describe historical held-out model evaluation and do not guarantee equivalent performance under new operating conditions.

### Ridge Regression

The Ridge Regression model estimates soluble phosphorus conversion using historical reactor operating conditions.

The simulator modifies four user-controlled model features while maintaining the remaining features at a fixed historical reference condition.

The application compares the scenario prediction against the baseline prediction to communicate the estimated difference in conversion.

### XGBoost

The XGBoost model estimates struvite yield using historical reactor features.

The yield model operates independently of the conversion simulator and provides a complementary assessment of phosphorus recovery performance.

## Application Architecture

The application follows Django's model-template-view architecture.

- Models: Reactor information, historical observations, and user scenarios.
- Views: Dashboard rendering, prediction workflows, authentication-dependent behavior, and API responses.
- Templates: Interactive web interfaces and performance visualizations.
- Forms: Scenario input collection and validation.
- ML prediction modules: Model loading, feature preparation, and inference.
- Database: SQLite for historical observations and saved scenarios.

### Prediction Workflow

1. The user enters operating conditions.
2. Django validates the submitted form.
3. Model inputs are checked against historical training ranges.
4. Physical consistency checks are performed.
5. The trained Ridge Regression model generates a scenario prediction.
6. A baseline prediction is generated for comparison.
7. Predicted conversion values are validated.
8. Results are displayed to guest users or saved for authenticated users.

## Technology Stack

- Python
- Django
- scikit-learn
- XGBoost
- pandas
- NumPy
- SciPy
- joblib
- SQLite
- python-dotenv
- HTML, CSS, and JavaScript
- PythonAnywhere

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/rishabhpuri34/RecoverIQ.git
cd RecoverIQ
```

### 2. Create a virtual environment

Python 3.13 is used in the deployed environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

For Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Example configuration for local development:

```env
DJANGO_SECRET_KEY=replace-with-your-own-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

Generate a unique secret key using:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Replace the placeholder secret key with the generated value.

The `.env` file is automatically loaded by Django and must never be committed to GitHub.

For production deployment, disable debug mode and configure the appropriate allowed hosts.

### 5. Initialize the database

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Configure reactor records

The application requires reactor records for scenario selection.

Reactor records can be configured through the Django administration interface or populated through the historical data import workflow when authorized data are available.

### 8. Import historical data (optional)

RecoverIQ includes a custom Django management command:

```bash
python manage.py import_historical_data
```

This command imports historical reactor conversion and yield measurements.

The required source data are confidential and are not distributed through the public repository. Review the import command configuration and obtain authorized source files before executing it.

Without historical observations, the dashboard will not reproduce the historical performance visualizations available in the deployed application.

### 9. Install authorized ML artifacts

The following five files are required to reproduce the complete machine learning functionality:

```text
ml_models/
├── recoveriq_ridge_practical_v1.pkl
├── recoveriq_baseline_v1.json
├── recoveriq_xgb_yield_v1.json
├── recoveriq_xgb_yield_baseline_v1.json
└── recoveriq_xgb_yield_metadata_v1.json
```

These files are excluded from GitHub to protect research confidentiality.

Authorized evaluators may request the model artifacts directly from the project developer, subject to research data-sharing approval.

Place the authorized files inside the `ml_models/` directory in the project root.

The original model training dataset is not required for inference when the necessary trained models and reference artifacts are available.

Serialized Python model files should only be loaded from trusted and authorized sources.

### 10. Run the application

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

Guest users can access the prediction tools without logging in. Authenticated users can additionally save scenarios and access their personal scenario history.

## Reproducibility and Research Data Privacy

The Django source code, database schema, templates, prediction integration, dependency specifications, and automated tests are provided through this repository.

The application can be initialized without confidential model artifacts or historical reactor datasets. However, reproducing the complete historical dashboard and generating actual ML predictions requires the corresponding authorized data and model files.

The publicly deployed application provides access to the working product without requiring evaluators to install or obtain these private artifacts.

## Automated Testing

RecoverIQ includes automated tests using Django's built-in testing framework.

Run the tests with:

```bash
python manage.py test core
```

The final test suite includes:

1. Public homepage availability.
2. Public simulator availability.
3. Scenario history authentication requirement.
4. User-specific scenario history privacy.
5. Authenticated prediction and database persistence.
6. Guest prediction display.
7. Guest prediction without scenario persistence.
8. Rejection of inputs outside historical training ranges.
9. Rejection of invalid model outputs.

### Final Test Results

| Metric | Result |
|---|---|
| Tests executed | 9 |
| Tests passed | 9 |
| Failures | 0 |
| Errors | 0 |
| Success rate | 100% |
| Execution time | 5.760 seconds |
| Test date | December 7, 2026 |

The prediction workflow tests use mocked model outputs and a synthetic reference baseline to verify application behavior without requiring confidential model artifacts.

These tests evaluate selected Django functionality, privacy protections, prediction integration, and validation behavior. They do not independently establish machine learning predictive accuracy.

## Security and Production Awareness

RecoverIQ incorporates the following safeguards:

- Django user authentication.
- User-specific scenario access.
- CSRF protection through Django.
- Server-side form validation.
- Historical training-range checks.
- Physical consistency checks for phosphorus inputs.
- Validation of predicted conversion values.
- Basic session-based guest prediction rate limiting.
- Environment-based secret key configuration.
- Exclusion of credentials, local databases, private research data, and trained model artifacts from Git.

The current rate-limiting mechanism is intended as a basic prototype safeguard rather than comprehensive production-grade abuse prevention.

## Model Limitations

RecoverIQ is a research prototype, not an autonomous operational control system.

- Predictions represent statistical associations rather than demonstrated causal effects.
- The baseline represents a fixed historical reference observation rather than live reactor conditions.
- Inputs within individual training ranges may still represent unusual combinations.
- Feed total phosphorus is fixed at its historical baseline value.
- Recycle flow does not currently influence the conversion prediction.
- The yield prediction is independent of the adjustable conversion simulator inputs.
- Predictions outside historical operating conditions may be unreliable.
- Model generalizability to other facilities requires further validation.
- No commands are transmitted to physical treatment equipment.

Predictions should support engineering interpretation rather than replace professional operational judgment.

## Future Development

Future development priorities include:

- Validation using additional operating conditions and facilities.
- Integration of real-time reactor monitoring data.
- Improved uncertainty quantification.
- Joint operating-condition validation.
- Enhanced yield prediction interactivity.
- More robust production security and request rate limiting.
- Improved deployment reproducibility through authorized demonstration datasets.

## Final Project Status

RecoverIQ is a functional, deployed intelligent web application developed for INFO 490.

The final P2-A4 submission includes:

- A working Django application.
- Two integrated machine learning models.
- Historical performance visualization.
- An interactive What-If Simulator.
- Public guest access.
- Authenticated scenario management.
- A structured reactor summary API.
- Nine passing automated tests.
- A recorded product demonstration.
- Installation and reproducibility documentation.

Final submission milestone: December 8, 2026.

## Developer

Rishabh Puri

Ph.D. Student, Environmental Engineering Sciences

University of Illinois Urbana-Champaign
