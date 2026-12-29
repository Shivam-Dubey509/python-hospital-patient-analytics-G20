"""
analysis.py  (Member B)
All the numbers: Pandas (groupby / pivot), NumPy statistics and follow-up rules.
Every function takes the CLEAN DataFrame and returns a result - no printing here.
"""
import numpy as np
import pandas as pd

from src.cleaning import CHRONIC_DIAGNOSES

# TUPLES: fixed age-group edges and labels used for grouping
AGE_BINS = (0, 18, 35, 50, 65, 120)
AGE_LABELS = ("0-17", "18-34", "35-49", "50-64", "65+")


def add_age_group(df):
    """Add an 'age_group' column using pd.cut (turns numbers into bands)."""
    out = df.copy()
    out["age_group"] = pd.cut(out["age"], bins=list(AGE_BINS), labels=list(AGE_LABELS), right=False)
    return out


def visit_frequency(df):
    """How many visits each patient made -> and how many patients made 1, 2, 3 ... visits."""
    per_patient = df.groupby("patient_id").size()
    distribution = per_patient.value_counts().sort_index()
    return per_patient, distribution


def common_diagnoses(df, top=8):
    """Most common diagnoses with count and percentage."""
    counts = df["diagnosis"].value_counts().head(top)
    percent = (counts / len(df) * 100).round(1)
    return pd.DataFrame({"visits": counts, "percent": percent})


def gender_wise_diagnosis(df):
    """Rows = diagnosis, columns = gender, values = number of visits (pivot table)."""
    known = df[df["gender"].isin(["Male", "Female"])]
    return pd.pivot_table(known, index="diagnosis", columns="gender", values="patient_id",
                          aggfunc="count", fill_value=0)


def age_group_wise_diagnosis(df):
    """Rows = age group, columns = diagnosis (groupby + unstack)."""
    d = add_age_group(df)
    return d.groupby(["age_group", "diagnosis"], observed=False).size().unstack(fill_value=0)


def age_statistics(df):
    """NumPy statistics on the age of unique patients."""
    ages = df.drop_duplicates("patient_id")["age"].to_numpy()
    return {
        "patients": int(len(ages)),
        "mean_age": round(float(np.mean(ages)), 1),
        "median_age": float(np.median(ages)),
        "std_dev": round(float(np.std(ages)), 1),
        "youngest": int(np.min(ages)),
        "oldest": int(np.max(ages)),
        "90th_percentile": float(np.percentile(ages, 90)),
    }


def average_age_by_diagnosis(df):
    """Average age of the patients for every diagnosis (groupby + mean)."""
    return df.groupby("diagnosis")["age"].mean().round(1).sort_values(ascending=False)


def health_readings(df):
    """Average BP and sugar per diagnosis, using the values pulled out by regex."""
    return df.groupby("diagnosis")[["systolic", "diastolic", "blood_sugar_mgdl"]].mean().round(1)


def monthly_visit_trend(df):
    """Number of visits in every month (resample by month)."""
    return df.set_index("visit_date").resample("MS").size()


def follow_up_interval(row):
    """
    Rule-based decision (control structures: if / elif / else).
    Returns the number of days after which the patient must come back, or None.
    """
    high_bp = pd.notna(row["systolic"]) and (row["systolic"] >= 140 or row["diastolic"] >= 90)
    high_sugar = pd.notna(row["blood_sugar_mgdl"]) and row["blood_sugar_mgdl"] >= 200

    if high_bp or high_sugar:
        return 15                      # dangerous readings -> come back soon
    elif row["diagnosis"] in CHRONIC_DIAGNOSES:
        return 30                      # chronic disease -> monthly check
    elif row["diagnosis"] in ("Anaemia", "Gastritis"):
        return 45
    else:
        return None                    # short illness - no follow-up needed


def flag_follow_ups(df, reference_date=None):
    """
    For each patient look at the LAST visit, add the follow-up interval (datetime
    arithmetic) and flag patients whose follow-up date has already passed.
    """
    if reference_date is None:
        reference_date = df["visit_date"].max()    # 'today' = newest visit in the data
    last = df.sort_values("visit_date").groupby("patient_id").tail(1).copy()
    last["follow_up_days"] = last.apply(follow_up_interval, axis=1)
    last = last.dropna(subset=["follow_up_days"])
    last["due_date"] = last["visit_date"] + pd.to_timedelta(last["follow_up_days"], unit="D")
    last["days_overdue"] = (reference_date - last["due_date"]).dt.days

    def status(days):
        if days > 0:
            return "OVERDUE"
        elif days >= -7:
            return "Due this week"
        return "Not yet due"

    last["status"] = last["days_overdue"].apply(status)
    cols = ["patient_id", "name", "age", "diagnosis", "visit_date", "follow_up_days",
            "due_date", "days_overdue", "status"]
    return last[cols].sort_values("days_overdue", ascending=False).reset_index(drop=True)
