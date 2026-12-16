"""Step 2: list every video each channel uploaded since 2022 and flag which are Shorts.

Input : config/channels_verified.csv
Output: data/raw/video_ids/<handle>.json  (one file per channel)
Re-run safe: channels that already have a file are skipped.
"""
import pandas as pd
from googleapiclient.errors import HttpError

from common import YT, CHANNELS_OUT, RAW_VIDEO_IDS, CUTOFF, save_json, file_name


def list_playlist(playlist_id):
    """Return the contentDetails of every item in a playlist, following all pages."""
    items, token = [], None
    while True:
        res = YT.playlistItems().list(
            part="contentDetails", playlistId=playlist_id, maxResults=50, pageToken=token
        ).execute()
        items += [item["contentDetails"] for item in res.get("items", [])]
        token = res.get("nextPageToken")
        if not token:
            return items


def get_short_ids(channel_id):
    """Shorts live in the hidden playlist 'UUSH' + channel ID without 'UC' (undocumented).
    Returns (set of Short video IDs, True if the playlist could be read)."""
    try:
        return {item["videoId"] for item in list_playlist("UUSH" + channel_id[2:])}, True
    except HttpError as e:
        print(f"  Shorts playlist not readable for {channel_id}: {e.status_code}")
        return set(), False


channels = pd.read_csv(CHANNELS_OUT, dtype=str).fillna("")

for _, ch in channels.iterrows():
    name = file_name(ch["channel_handle"])
    out_file = RAW_VIDEO_IDS / f"{name}.json"
    if out_file.exists():
        print(f"{name}: already collected, skipping")
        continue

    try:
        short_ids, shorts_ok = get_short_ids(ch["verified_channel_id"])
        uploads = list_playlist(ch["uploads_playlist_id"])
    except HttpError as e:
        print(f"{name}: API error {e}")
        continue

    videos = [
        {
            "video_id": v["videoId"],
            "channel_id": ch["verified_channel_id"],
            "channel_handle": ch["channel_handle"],
            "is_short": v["videoId"] in short_ids,
            "shorts_playlist_ok": shorts_ok,
        }
        for v in uploads
        if v.get("videoPublishedAt", "") >= CUTOFF
    ]
    save_json(out_file, videos)
    print(f"{name}: {len(videos)} videos since 2022, {sum(v['is_short'] for v in videos)} Shorts")