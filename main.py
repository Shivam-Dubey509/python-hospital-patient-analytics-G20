"""
main.py - runs the WHOLE project from start to finish:
    python main.py
Steps: 1 load data -> 2 clean -> 3 manage records -> 4 analyse -> 5 follow-ups -> 6 charts
"""
import subprocess
import sys
from pathlib import Path

import pandas as pd

from src import analysis, cleaning, visuals
from src.records import PatientRegistry

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "patients_raw.csv"
OUT = ROOT / "outputs"


def heading(text):
    print("\n" + "=" * 62 + f"\n{text}\n" + "=" * 62)


def main():
    OUT.mkdir(exist_ok=True)

    # STEP 1 - load (create the dataset first if it does not exist yet)
    heading("STEP 1: LOAD DATA")
    if not RAW.exists():
        subprocess.run([sys.executable, str(ROOT / "data" / "generate_data.py")], check=True)
    raw = pd.read_csv(RAW)
    print(f"Raw file loaded: {raw.shape[0]} rows x {raw.shape[1]} columns")
    print(raw.head(5).to_string(index=False))

    # STEP 2 - clean (regex + pandas)
    heading("STEP 2: CLEAN DATA (regex)")
    df, report = cleaning.clean_patients(raw)
    for key, value in report.items():
        print(f"  {key:<24}: {value}")
    print("\nCleaned sample:")
    print(df[["patient_id", "age", "gender", "visit_date", "diagnosis", "systolic",
              "diastolic", "blood_sugar_mgdl"]].head(5).to_string(index=False))
    df.to_csv(OUT / "cleaned_patients.csv", index=False)

    # STEP 3 - patient record management (class + dictionary)
    heading("STEP 3: PATIENT RECORDS")
    registry = PatientRegistry()
    registry.load_from_dataframe(df)
    print(f"Patients in registry: {registry.total_patients()}")
    print(registry.summary("PT-0001"))
    print(registry.summary("PT-0002"))

    # STEP 4 - analysis (pandas groupby / pivot + numpy)
    heading("STEP 4: ANALYSIS")
    per_patient, distribution = analysis.visit_frequency(df)
    print("Visit frequency (patients by number of visits):")
    print(distribution.rename_axis("visits").to_string())
    print(f"Average visits per patient: {per_patient.mean():.2f}")

    diag = analysis.common_diagnoses(df)
    print("\nMost common diagnoses:")
    print(diag.to_string())

    print("\nAge statistics (NumPy):")
    for key, value in analysis.age_statistics(df).items():
        print(f"  {key:<16}: {value}")

    print("\nAverage age by diagnosis:")
    print(analysis.average_age_by_diagnosis(df).to_string())

    gender_pivot = analysis.gender_wise_diagnosis(df)
    print("\nGender-wise diagnosis (pivot table):")
    print(gender_pivot.to_string())

    print("\nAge-group-wise diagnosis (groupby):")
    print(analysis.age_group_wise_diagnosis(df).to_string())

    print("\nAverage health readings per diagnosis (from regex-extracted BP and sugar):")
    print(analysis.health_readings(df).to_string())

    # STEP 5 - follow-up flagging (control structures + datetime)
    heading("STEP 5: FOLLOW-UP FLAGS")
    follow = analysis.flag_follow_ups(df)
    follow.to_csv(OUT / "follow_up_patients.csv", index=False)
    print(follow["status"].value_counts().to_string())
    print("\nTop 5 most overdue patients:")
    print(follow.head(5).to_string(index=False))

    # STEP 6 - charts
    heading("STEP 6: CHARTS")
    monthly = analysis.monthly_visit_trend(df)
    paths = [
        visuals.diagnosis_bar_chart(diag),
        visuals.age_histogram(df),
        visuals.visit_trend_line(monthly),
        visuals.gender_diagnosis_chart(gender_pivot),
    ]
    for p in paths:
        print("Saved:", p.relative_to(ROOT))
    print("\nDONE - all results are in the outputs/ folder.")


if __name__ == "__main__":
    main()
