"""Step 5a: keyword baseline. Label each video from words in its title.

Input : data/labels/content_gold_100.csv  (your 100 hand labels)
Output: data/labels/gold_keyword.csv      (adds a keyword_label column)
"""
import pandas as pd

# Checked in this order: the first list that matches wins
CAREER = ["interview", "internship", "job", "placement", "roadmap", "salary", "career", "hired"]
TECH_NEWS = ["news", "launch", "layoff", "future of", "takeaways", "kill"]
OTHER = ["live", "podcast", "q&a", "announcement", "update", "introducing"]


def keyword_label(title):
    """Return one of the 4 labels for a video title."""
    title = title.lower()
    if any(word in title for word in CAREER):
        return "Career & jobs"
    if any(word in title for word in TECH_NEWS):
        return "Tech news"
    if any(word in title for word in OTHER):
        return "Other"
    return "Tutorial"


data = pd.read_csv("data/labels/content_gold_100.csv")
data["keyword_label"] = data["title"].apply(keyword_label)
data.to_csv("data/labels/gold_keyword.csv", index=False)

print(data["keyword_label"].value_counts())
print(f"\nMatches your labels: {(data['keyword_label'] == data['my_label']).mean():.0%}")