# Hospital Patient Records & Health Analytics System

**Group:** G20 | **Project:** P18 | **Course:** Python PG Group Project

**Members:** Shivam Dubey (FM1215) and Yash Kharat (FM1209) 

## Problem Statement
Small clinics need a simple system to manage patient records while gaining basic population-health
insights. This project manages patient visit records and analyses common conditions, visit
frequency and demographic patterns, and flags patients who are due for a follow-up.

## What the project does
1. **Loads** a messy patient-visit dataset (dates, gender, diagnosis, BP and sugar typed in many different ways).
2. **Cleans** it with regular expressions and Pandas.
3. **Manages records** with a `PatientRegistry` class (dictionary of patient -> visits).
4. **Analyses** visit frequency, common diagnoses, age/gender patterns (Pandas groupby / pivot, NumPy statistics).
5. **Flags follow-ups** using date rules (control structures + datetime).
6. **Draws charts** with Matplotlib and saves them as PNG files.

## Dataset
`data/generate_data.py` creates `data/patients_raw.csv` (633 rows, 350 patients, year 2025).
It is deliberately messy: mixed date formats (`2025-03-01`, `01/03/2025`, `01-Mar-25`), different gender
spellings, BP as text (`BP: 120/80`), sugar as text (`110 mg/dl`), many spellings of one diagnosis
(`HTN`, `High BP`), missing values, invalid ids and 15 duplicate rows. The data is **synthetic** (no real patients).

## How to run
```bash
pip install -r requirements.txt
python main.py
```
`main.py` creates the dataset if it is missing, then runs all six steps. Results go to `outputs/`.

## Project structure
```
python-hospital-patient-analytics-G20/
├── data/         generate_data.py, patients_raw.csv
├── src/          cleaning.py · records.py · analysis.py · visuals.py
├── outputs/      charts (PNG), cleaned_patients.csv, follow_up_patients.csv
├── screenshots/  execution screenshots
├── main.py       runs the whole project
├── requirements.txt
└── README.md
```

## Regular expressions used (`src/cleaning.py`)
| Task | Pattern | Example |
|---|---|---|
| Split blood pressure | `(\d{2,3})\s*/\s*(\d{2,3})` | `BP: 120/80 mmHg` -> 120, 80 |
| Extract sugar value | `(\d{2,3})` | `110 mg/dl`, `sugar 110` -> 110 |
| Standardise diagnosis | `hypertens\|htn\|high\s*(bp\|blood)` ... | `HTN`, `High BP` -> Hypertension |
| Validate patient id | `^PT-\d{4}$` | `BAD-ID` is rejected |
| Detect date format | `\d{4}-\d{2}-\d{2}`, `\d{2}/\d{2}/\d{4}`, `\d{2}-[A-Za-z]{3}-\d{2}` | 3 formats -> one date |

## Python concepts used
- **List:** list of visit dictionaries per patient
- **Tuple:** `AGE_BINS`, `AGE_LABELS`, `AGE_RANGE`, and `(systolic, diastolic)` returned by the BP function
- **Dictionary:** `DIAGNOSIS_PATTERNS`, `PatientRegistry.patients`
- **Set:** `VALID_GENDERS`, `CHRONIC_DIAGNOSES`
- **Functions and modules:** `src/` package with four modules
- **Class (bonus):** `PatientRegistry`
- **NumPy:** mean, median, std, min, max, percentile of age
- **Pandas:** cleaning, `groupby`, `pivot_table`, `value_counts`, `resample`, `pd.cut`
- **datetime:** follow-up due date = last visit + interval

## Follow-up rules
| Condition | Come back after |
|---|---|
| BP >= 140/90 **or** sugar >= 200 mg/dl | 15 days |
| Chronic disease (Diabetes, Hypertension, Asthma) | 30 days |
| Anaemia or Gastritis | 45 days |
| Short illness (fever, cold, migraine) | no follow-up |

## Charts
| | |
|---|---|
| ![Diagnosis](outputs/1_diagnosis_frequency.png) | ![Age](outputs/2_age_distribution.png) |
| ![Trend](outputs/3_monthly_visit_trend.png) | ![Gender](outputs/4_gender_wise_diagnosis.png) |

## Execution screenshots
![Load and clean](screenshots/run_1_load_and_clean.png)
![Analysis](screenshots/run_2_analysis.png)
![Follow-ups](screenshots/run_3_followup_and_charts.png)

## Key findings
- Hypertension is the most common diagnosis (23.7% of visits), followed by viral fever and type 2 diabetes.
- Hypertension and diabetes patients are older on average (about 51-53 years) than asthma patients (about 26).
- 179 of 208 patients who need follow-up are overdue (as of the newest visit date in the data).

## Resume bullet
*Developed a patient-record management system with a population-health analytics module that cleans 600+ visit records with regex and Pandas, uses NumPy for demographic pattern analysis, and visualises diagnosis and visit trends with Matplotlib.*

## Group members
| Name | Roll No | Contribution |
|---|---|---|
| Shivam Dubey | FM1215 | Data creation, regex cleaning, data structures (`generate_data.py`, `cleaning.py`, `records.py`) |
| Yash Kharat | FM1209 | NumPy/Pandas analysis and visualisation (`analysis.py`, `visuals.py`) |
| Both | | README, slides, testing |
