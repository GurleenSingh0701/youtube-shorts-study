"""Shared setup used by every collection script: API client, file paths, small helpers."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()
YT = build("youtube", "v3", developerKey=os.getenv("API_KEY"))

# Input / output locations (run scripts from the project root)
CHANNELS_IN = Path("config/channels_phase1_revised_2026-12-12.csv")
CHANNELS_OUT = Path("config/channels_verified.csv")
RAW_CHANNELS = Path("data/raw/channels")         # script 01: channels.list responses
RAW_VIDEO_IDS = Path("data/raw/video_ids")       # script 02: video IDs + Shorts flag
RAW_DETAILS = Path("data/raw/video_details")     # script 03: videos.list responses
CLEAN_VIDEOS = Path("data/clean/videos.parquet")  # script 03: final table

CUTOFF = "2022-01-01T00:00:00Z"  # keep videos published on or after this date


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def file_name(handle):
    """'@CodeWithHarry' -> 'CodeWithHarry' (safe file name)."""
    return handle.strip().lstrip("@")