"""Step 3: get details (title, length, views...) for every video and build the clean table.

Input : data/raw/video_ids/<handle>.json
Output: data/raw/video_details/<handle>.json  (raw API items, never edited)
        data/clean/videos.parquet             (one row per video)
Re-run safe: channels whose details file exists are not fetched again.
"""
from datetime import datetime, timezone

import pandas as pd

from common import YT, RAW_VIDEO_IDS, RAW_DETAILS, CLEAN_VIDEOS, save_json, load_json


def fetch_details(video_ids):
    """Call videos.list for 50 IDs at a time and return all items."""
    items = []
    for start in range(0, len(video_ids), 50):
        res = YT.videos().list(
            part="snippet,contentDetails,statistics,liveStreamingDetails",
            id=",".join(video_ids[start:start + 50]),
        ).execute()
        items += res.get("items", [])
    return items


def to_row(item, id_info, collected_at):
    """Turn one videos.list item into one flat table row."""
    snippet, stats = item["snippet"], item.get("statistics", {})
    return {
        "video_id": item["id"],
        "channel_id": id_info["channel_id"],
        "channel_handle": id_info["channel_handle"],
        "title": snippet["title"],
        "description_300": snippet.get("description", "")[:300],
        "published_at": snippet["publishedAt"],
        "duration_iso": item["contentDetails"].get("duration"),
        "view_count": stats.get("viewCount"),
        "like_count": stats.get("likeCount"),        # missing if likes are hidden
        "comment_count": stats.get("commentCount"),  # missing if comments are off
        "category_id": snippet.get("categoryId"),
        "is_live": "liveStreamingDetails" in item,
        "is_short": id_info["is_short"],
        "shorts_playlist_ok": id_info["shorts_playlist_ok"],
        "collected_at": collected_at,
    }


rows = []
for ids_file in sorted(RAW_VIDEO_IDS.glob("*.json")):
    name = ids_file.stem
    id_info = {v["video_id"]: v for v in load_json(ids_file)}

    details_file = RAW_DETAILS / f"{name}.json"
    if not details_file.exists():
        collected_at = datetime.now(timezone.utc).isoformat()
        save_json(details_file, {"collected_at": collected_at, "items": fetch_details(list(id_info))})

    saved = load_json(details_file)
    rows += [to_row(item, id_info[item["id"]], saved["collected_at"]) for item in saved["items"]]
    print(f"{name}: {len(id_info)} IDs -> {len(saved['items'])} with details")

videos = pd.DataFrame(rows)
for col in ["view_count", "like_count", "comment_count"]:
    videos[col] = pd.to_numeric(videos[col]).astype("Int64")  # keeps missing as <NA>, not 0

CLEAN_VIDEOS.parent.mkdir(parents=True, exist_ok=True)
videos.to_parquet(CLEAN_VIDEOS, index=False)
print(f"\nSaved {len(videos)} videos from {videos.channel_handle.nunique()} channels "
      f"({videos.is_short.sum()} Shorts) -> {CLEAN_VIDEOS}")