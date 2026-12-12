"""
records.py  (Member A)
A small class that MANAGES patient records: add a visit, look up a patient's history.
Uses a dictionary of lists (patient_id -> list of visit dictionaries).
"""


class PatientRegistry:
    def __init__(self):
        # DICT of LISTS: {"PT-0001": [ {visit1}, {visit2} ], ...}
        self.patients = {}

    def add_visit(self, patient_id, name, age, gender, visit_date, diagnosis):
        """Add one visit. Creates the patient if they are new."""
        if patient_id not in self.patients:
            self.patients[patient_id] = {"name": name, "age": age, "gender": gender, "visits": []}
        self.patients[patient_id]["visits"].append({"date": visit_date, "diagnosis": diagnosis})

    def load_from_dataframe(self, df):
        """Fill the registry from the cleaned DataFrame."""
        for row in df.itertuples():
            self.add_visit(row.patient_id, row.name, row.age, row.gender, row.visit_date, row.diagnosis)

    def get_history(self, patient_id):
        """Return all visits of one patient (or an empty list)."""
        patient = self.patients.get(patient_id)
        return patient["visits"] if patient else []

    def visit_count(self, patient_id):
        return len(self.get_history(patient_id))

    def total_patients(self):
        return len(self.patients)

    def summary(self, patient_id):
        """One readable line about a patient."""
        p = self.patients.get(patient_id)
        if p is None:
            return f"{patient_id}: not found"
        last = p["visits"][-1]
        return (f"{patient_id} | {p['name']} | {p['age']} yrs | {p['gender']} | "
                f"{len(p['visits'])} visit(s) | last: {last['date']:%d-%b-%Y} ({last['diagnosis']})")
