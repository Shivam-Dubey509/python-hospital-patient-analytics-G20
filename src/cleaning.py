"""
cleaning.py  (Member A)
Turns the messy raw CSV into a clean table.
Uses regular expressions (re) for: patient id, blood pressure, blood sugar,
diagnosis names and date formats.
"""
import re

import pandas as pd

# ---------- data structures used in this module ----------
VALID_GENDERS = {"Male", "Female"}                       # SET   : fast membership check
CHRONIC_DIAGNOSES = {"Type 2 Diabetes", "Hypertension", "Asthma"}   # SET
AGE_RANGE = (0, 110)                                     # TUPLE : (min, max) - cannot change

# DICT: regex pattern -> standard diagnosis name. First pattern that matches wins.
DIAGNOSIS_PATTERNS = {
    r"diabet|t2dm":                         "Type 2 Diabetes",
    r"hypertens|htn|high\s*(bp|blood)":      "Hypertension",
    r"viral|fever|pyrexia":                  "Viral Fever",
    r"asthma":                               "Asthma",
    r"cold|cough|urti":                      "Common Cold",
    r"gastr|acid":                           "Gastritis",
    r"migraine|headache":                    "Migraine",
    r"an(a)?emi":                            "Anaemia",
}

# REGEX patterns, compiled once so they are fast
PATIENT_ID_RE = re.compile(r"^PT-\d{4}$")                 # PT-0001
BP_RE = re.compile(r"(\d{2,3})\s*/\s*(\d{2,3})")          # 120/80 , 120 / 80 , BP: 120/80
SUGAR_RE = re.compile(r"(\d{2,3})")                       # 110 from '110 mg/dl' or 'sugar 110'


def is_valid_patient_id(pid):
    """Return True only for ids like PT-0001."""
    return bool(PATIENT_ID_RE.match(str(pid)))


def split_blood_pressure(text):
    """'BP: 120/80 mmHg' -> (120, 80).  Returns (None, None) if no match."""
    if pd.isna(text):
        return (None, None)
    m = BP_RE.search(str(text))
    if m is None:
        return (None, None)
    return (int(m.group(1)), int(m.group(2)))


def extract_sugar(text):
    """'110 mg/dl' / 'sugar 110' / '110mg/dL' -> 110"""
    if pd.isna(text):
        return None
    m = SUGAR_RE.search(str(text))
    return int(m.group(1)) if m else None


def standardise_diagnosis(text):
    """'HTN', 'High BP', 'hypertension ' -> 'Hypertension'"""
    if pd.isna(text):
        return "Unknown"
    t = str(text).strip().lower()
    for pattern, standard_name in DIAGNOSIS_PATTERNS.items():
        if re.search(pattern, t):
            return standard_name
    return "Other"


def clean_gender(text):
    """'m', 'MALE', 'F' -> 'Male' / 'Female', otherwise None."""
    if pd.isna(text):
        return None
    t = str(text).strip().lower()
    result = "Male" if t.startswith("m") else "Female" if t.startswith("f") else None
    return result if result in VALID_GENDERS else None


def parse_date(text):
    """Understands 2025-03-01, 01/03/2025 and 01-Mar-25. Returns a Timestamp."""
    text = str(text).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return pd.to_datetime(text, format="%Y-%m-%d")
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", text):
        return pd.to_datetime(text, format="%d/%m/%Y")
    if re.fullmatch(r"\d{2}-[A-Za-z]{3}-\d{2}", text):
        return pd.to_datetime(text, format="%d-%b-%y")
    return pd.NaT


def clean_patients(raw):
    """Main cleaning function. Returns (clean_dataframe, report_dictionary)."""
    df = raw.copy()
    report = {"raw_rows": len(df)}

    # 1. remove exact duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    report["duplicates_removed"] = before - len(df)

    # 2. drop rows whose patient id does not look like PT-0001
    before = len(df)
    df = df[df["patient_id"].apply(is_valid_patient_id)]
    report["invalid_ids_removed"] = before - len(df)

    # 3. standardise text columns with the regex helper functions
    df["gender"] = df["gender"].apply(clean_gender)
    df["diagnosis"] = df["diagnosis"].apply(standardise_diagnosis)
    df["visit_date"] = df["visit_date"].apply(parse_date)

    bp = df["blood_pressure"].apply(split_blood_pressure)
    df["systolic"] = bp.apply(lambda x: x[0])
    df["diastolic"] = bp.apply(lambda x: x[1])
    df["blood_sugar_mgdl"] = df["blood_sugar"].apply(extract_sugar)
    df = df.drop(columns=["blood_pressure", "blood_sugar"])

    # 4. numeric clean-up with NumPy/Pandas: wrong ages -> missing, then fill with the median age
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df.loc[(df["age"] < AGE_RANGE[0]) | (df["age"] > AGE_RANGE[1]), "age"] = None
    report["missing_age_filled"] = int(df["age"].isna().sum())
    df["age"] = df["age"].fillna(df["age"].median()).astype(int)

    report["missing_gender_filled"] = int(df["gender"].isna().sum())
    df["gender"] = df["gender"].fillna("Unknown")

    # 5. drop rows with an unreadable date and sort by patient and date
    df = df.dropna(subset=["visit_date"]).sort_values(["patient_id", "visit_date"]).reset_index(drop=True)
    report["clean_rows"] = len(df)
    return df, report
