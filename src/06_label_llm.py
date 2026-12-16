"""Step 5b: label the 100 hand-labelled videos with a local LLM via Ollama.

Runs twice: once with title + description ("full"), once with the title only ("title").
Input : data/labels/gold_keyword.csv
Output: data/labels/gold_llm.csv  (adds llm_full and llm_title columns)
"""
import json
import time

import ollama
import pandas as pd

MODEL = "qwen3:8b"
BATCH_SIZE = 10   # how many videos we send to the model in one request
LABELS = ["Tutorial", "Career & jobs", "Tech news", "Other"]

PROMPT = """You label YouTube videos from Indian tech-education channels.
Give each video exactly one label:
- Tutorial: teaches a specific skill, tool or topic, including course lectures and full courses.
- Career & jobs: placements, interviews, internships, salary, career advice, learning roadmaps.
- Tech news: news, launches, layoffs, product or trend opinions and reviews.
- Other: anything else, such as vlogs, live Q&A, podcasts, announcements, promotions.
Return a JSON list "labels" with exactly one label per video, in the same order as the videos."""


def answer_shape(n):
    """JSON shape the model must follow: a list of exactly n labels, each one of our 4."""
    return {
        "type": "object",
        "properties": {"labels": {"type": "array", "items": {"type": "string", "enum": LABELS},
                                  "minItems": n, "maxItems": n}},
        "required": ["labels"],
    }


def make_batch_text(rows, with_description):
    """Turn up to 10 videos into one numbered list of text for the model."""
    lines = []
    for number, (_, row) in enumerate(rows.iterrows(), start=1):
        line = f"{number}. Title: {row['title']}"
        if with_description:
            line += f" | Description: {row['description_300']}"
        lines.append(line)
    return "\n".join(lines)


def ask_model(batch_text, n):
    """Send one batch; return a list of n labels, or None if the answer is unusable."""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": PROMPT},
                  {"role": "user", "content": batch_text}],
        format=answer_shape(n),       # forces a list of exactly n valid labels
        think=False,                  # no "thinking" step: much faster for simple labelling
        options={"temperature": 0},   # same input -> same answer
    )
    try:
        labels = json.loads(response.message.content)["labels"]
    except (json.JSONDecodeError, KeyError):
        return None
    if len(labels) != n or any(label not in LABELS for label in labels):
        return None
    return labels


def label_batch(rows, with_description):
    """Label up to 10 videos: try the batch twice, then fall back to one video at a time."""
    n = len(rows)
    for _ in range(2):
        labels = ask_model(make_batch_text(rows, with_description), n)
        if labels:
            return labels
    print("    batch failed twice, labelling one by one")
    return [(ask_model(make_batch_text(rows.iloc[[k]], with_description), 1) or ["MISSING"])[0]
            for k in range(n)]


def label_all(data, with_description):
    """Label every row, 10 at a time. Returns one label per row, in order."""
    labels = []
    for start in range(0, len(data), BATCH_SIZE):
        rows = data.iloc[start:start + BATCH_SIZE]   # the next 10 videos
        t0 = time.time()                             # start the stopwatch
        labels += label_batch(rows, with_description)
        print(f"  videos {start + 1}-{start + len(rows)}: {time.time() - t0:.1f} s")
    return labels


data = pd.read_csv("data/labels/gold_keyword.csv", keep_default_na=False)

for name, with_description in [("llm_full", True), ("llm_title", False)]:
    print(f"\n{name} ({'title + description' if with_description else 'title only'}), model {MODEL}")
    t0 = time.time()
    data[name] = label_all(data, with_description)
    total = time.time() - t0
    print(f"  total {total:.0f} s = {total / len(data):.1f} s per video "
          f"-> all 17,353 videos would take about {total / len(data) * 17353 / 3600:.1f} hours")
    print(f"  matches your labels: {(data[name] == data['my_label']).mean():.0%}")
    print(f"  label counts: {data[name].value_counts().to_dict()}")
    data.to_csv("data/labels/gold_llm.csv", index=False)   # save after each run

print("\nSaved data/labels/gold_llm.csv")