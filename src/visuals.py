"""
visuals.py  (Member B)
Draws the charts with Matplotlib and saves them as PNG files in outputs/.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")          # draw without opening a window (works on any computer)
import matplotlib.pyplot as plt

BLUE = "#1f77b4"
OUT = Path(__file__).resolve().parent.parent / "outputs"


def _save(fig, name):
    OUT.mkdir(exist_ok=True)
    path = OUT / name
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def diagnosis_bar_chart(diag_table):
    """Chart 1: which diagnoses are the most common."""
    fig, ax = plt.subplots(figsize=(9, 5))
    data = diag_table["visits"].sort_values()
    bars = ax.barh(data.index, data.values, color=BLUE)
    ax.bar_label(bars, padding=3)
    ax.set_title("Most Common Diagnoses")
    ax.set_xlabel("Number of visits")
    ax.spines[["top", "right"]].set_visible(False)
    return _save(fig, "1_diagnosis_frequency.png")


def age_histogram(df):
    """Chart 2: how old are our patients (one count per patient)."""
    ages = df.drop_duplicates("patient_id")["age"]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(ages, bins=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90], color=BLUE, edgecolor="white")
    ax.axvline(ages.mean(), color="red", linestyle="--", label=f"Mean age = {ages.mean():.1f}")
    ax.set_title("Age Distribution of Patients")
    ax.set_xlabel("Age (years)")
    ax.set_ylabel("Number of patients")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    return _save(fig, "2_age_distribution.png")


def visit_trend_line(monthly):
    """Chart 3: how many visits happened in each month."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(monthly.index, monthly.values, marker="o", color=BLUE, linewidth=2)
    ax.set_title("Monthly Visit Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Number of visits")
    ax.set_xticks(monthly.index)
    ax.set_xticklabels([d.strftime("%b") for d in monthly.index])   # Jan, Feb, Mar ...
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    return _save(fig, "3_monthly_visit_trend.png")


def gender_diagnosis_chart(pivot):
    """Chart 4 (extra): male vs female visits for each diagnosis."""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    pivot.plot(kind="bar", ax=ax, color=["#e377c2", BLUE])
    ax.set_title("Diagnosis by Gender")
    ax.set_xlabel("")
    ax.set_ylabel("Number of visits")
    ax.tick_params(axis="x", rotation=30)
    ax.spines[["top", "right"]].set_visible(False)
    return _save(fig, "4_gender_wise_diagnosis.png")
