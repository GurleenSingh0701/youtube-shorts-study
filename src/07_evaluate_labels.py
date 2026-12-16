"""Step 5c: compare each labelling method with your 100 hand labels.

Input : data/labels/gold_llm.csv  (my_label + keyword_label + llm_full + llm_title)
Output: reports/results/label_evaluation.csv  (one row per method: accuracy and macro F1)
"""
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

LABELS = ["Tutorial", "Career & jobs", "Tech news", "Other"]
METHODS = {"keyword_label": "Keyword rules",
           "llm_full": "LLM, title + description",
           "llm_title": "LLM, title only"}

data = pd.read_csv("data/labels/gold_llm.csv", keep_default_na=False)
truth = data["my_label"]
summary = []

for column, name in METHODS.items():
    predicted = data[column]
    print(f"\n=== {name} ===")
    print(classification_report(truth, predicted, labels=LABELS, zero_division=0))

    # Rows = your label, columns = the method's label. The diagonal is where they agree.
    matrix = pd.DataFrame(confusion_matrix(truth, predicted, labels=LABELS),
                          index=[f"you: {l}" for l in LABELS], columns=LABELS)
    print(matrix.to_string())

    summary.append({"method": name,
                    "accuracy": round(accuracy_score(truth, predicted), 3),
                    "macro_f1": round(f1_score(truth, predicted, labels=LABELS,
                                               average="macro", zero_division=0), 3)})

summary = pd.DataFrame(summary)
print("\n=== Summary ===")
print(summary.to_string(index=False))
print(f"\nAlways guessing 'Tutorial' would score: {(truth == 'Tutorial').mean():.0%}")

Path("reports/results").mkdir(parents=True, exist_ok=True)
summary.to_csv("reports/results/label_evaluation.csv", index=False)