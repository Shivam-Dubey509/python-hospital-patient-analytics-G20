"""
generate_data.py
Creates a realistic but MESSY patient-visit dataset (data/patients_raw.csv).

Why messy? The project must show data cleaning, so we deliberately add:
  * mixed date formats        (2025-03-01, 01/03/2025, 1-Mar-25)
  * mixed gender spellings    (M, male, Female, f ...)
  * blood pressure as text    ("120/80", "BP: 120/80", "120 / 80")
  * blood sugar as text       ("110 mg/dl", "110mg/dL", "sugar 110")
  * many spellings of the same diagnosis (HTN, High BP, hypertension ...)
  * missing values and duplicate rows
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(42)  # same data every run, so results can be repeated

N_PATIENTS = 350
START = date(2025, 1, 1)
END = date(2025, 12, 31)

FIRST = ["Aarav", "Riya", "Vivaan", "Anaya", "Rohan", "Sneha", "Aditya", "Pooja", "Karan",
         "Neha", "Arjun", "Isha", "Manish", "Kavya", "Rahul", "Divya", "Amit", "Meera"]
LAST = ["Sharma", "Patil", "Singh", "Verma", "Jadhav", "Khan", "Gupta", "Kulkarni",
        "Mishra", "Nair", "Shah", "Dubey", "Yadav", "More"]

# standard diagnosis -> different ways it gets typed in real life
DIAGNOSIS_SPELLINGS = {
    "Type 2 Diabetes": ["Type 2 Diabetes", "diabetes mellitus type-2", "T2DM", "Diabetes", "type2 diabetes"],
    "Hypertension": ["Hypertension", "HTN", "High BP", "high blood pressure", "hypertension "],
    "Viral Fever": ["Viral Fever", "viral fever", "Fever", "fever (viral)", "pyrexia"],
    "Asthma": ["Asthma", "asthma", "Bronchial Asthma", "ASTHMA "],
    "Common Cold": ["Common Cold", "cold & cough", "Cold and Cough", "URTI", "cold"],
    "Gastritis": ["Gastritis", "gastritis", "acidity", "Acid Reflux"],
    "Migraine": ["Migraine", "migraine", "Headache (migraine)"],
    "Anaemia": ["Anaemia", "anemia", "Iron deficiency anaemia"],
}
# how common each diagnosis is (weights) - fever and cold are most common
WEIGHTS = {"Type 2 Diabetes": 16, "Hypertension": 18, "Viral Fever": 22, "Asthma": 8,
           "Common Cold": 18, "Gastritis": 9, "Migraine": 5, "Anaemia": 4}


def messy_date(d):
    """Return the same date written in one of three different formats."""
    style = random.choice([1, 2, 3])
    if style == 1:
        return d.strftime("%Y-%m-%d")      # 2025-03-01
    if style == 2:
        return d.strftime("%d/%m/%Y")      # 01/03/2025
    return d.strftime("%d-%b-%y")          # 01-Mar-25


def messy_gender(g):
    options = {"Male": ["M", "Male", "male", "MALE"], "Female": ["F", "Female", "female", "FEMALE"]}
    return random.choice(options[g])


def make_bp(diagnosis):
    """Hypertension patients get higher readings on average."""
    if diagnosis == "Hypertension":
        sys_, dia = random.randint(135, 180), random.randint(85, 110)
    else:
        sys_, dia = random.randint(100, 138), random.randint(65, 88)
    return random.choice([f"{sys_}/{dia}", f"{sys_} / {dia}", f"BP: {sys_}/{dia}", f"{sys_}/{dia} mmHg"])


def make_sugar(diagnosis):
    if diagnosis == "Type 2 Diabetes":
        v = random.randint(150, 320)
    else:
        v = random.randint(75, 135)
    return random.choice([f"{v} mg/dl", f"{v}mg/dL", f"sugar {v}", f"{v}"])


def main():
    names = [f"{random.choice(FIRST)} {random.choice(LAST)}" for _ in range(N_PATIENTS)]
    diagnoses = list(WEIGHTS)
    weights = list(WEIGHTS.values())
    days_span = (END - START).days
    rows = []

    for i in range(N_PATIENTS):
        pid = f"PT-{i + 1:04d}"
        # age depends a little on the condition so the charts show a pattern
        main_dx = random.choices(diagnoses, weights)[0]
        if main_dx in ("Type 2 Diabetes", "Hypertension"):
            age = int(min(90, max(25, random.gauss(55, 12))))
        elif main_dx == "Asthma":
            age = int(min(80, max(3, random.gauss(30, 18))))
        else:
            age = int(min(85, max(1, random.gauss(35, 18))))
        gender = random.choice(["Male", "Female"])

        n_visits = random.choices([1, 2, 3, 4, 5], [40, 28, 18, 9, 5])[0]
        first_visit = START + timedelta(days=random.randint(0, days_span - 5))
        visit_day = first_visit
        for _ in range(n_visits):
            if visit_day > END:
                break
            # chronic patients keep the same diagnosis; others may change
            dx = main_dx if main_dx in ("Type 2 Diabetes", "Hypertension", "Asthma") or random.random() < 0.7 \
                else random.choices(diagnoses, weights)[0]
            rows.append({
                "patient_id": pid,
                "name": names[i],
                "age": age,
                "gender": messy_gender(gender),
                "visit_date": messy_date(visit_day),
                "diagnosis": random.choice(DIAGNOSIS_SPELLINGS[dx]),
                "blood_pressure": make_bp(dx),
                "blood_sugar": make_sugar(dx),
            })
            visit_day += timedelta(days=random.randint(14, 90))

    df = pd.DataFrame(rows)

    # ---- add the mess ----
    n = len(df)
    df.loc[df.sample(frac=0.03, random_state=1).index, "age"] = None            # missing age
    df.loc[df.sample(frac=0.02, random_state=2).index, "gender"] = None         # missing gender
    df.loc[df.sample(frac=0.03, random_state=3).index, "blood_pressure"] = None # missing BP
    df.loc[df.sample(frac=0.03, random_state=4).index, "blood_sugar"] = None    # missing sugar
    df.loc[df.sample(frac=0.01, random_state=5).index, "patient_id"] = "BAD-ID"  # invalid ids
    dupes = df.sample(n=15, random_state=6)                                     # duplicate rows
    df = pd.concat([df, dupes], ignore_index=True).sample(frac=1, random_state=7).reset_index(drop=True)

    out = Path(__file__).parent / "patients_raw.csv"
    df.to_csv(out, index=False)
    print(f"Generated {len(df)} raw visit records for {N_PATIENTS} patients -> {out}")


if __name__ == "__main__":
    main()
