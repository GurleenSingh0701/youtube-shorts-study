"""Step 1: verify every channel handle with channels.list and save its details.

Input : config/channels_phase1_revised_2026-12-12.csv
Output: config/channels_verified.csv + data/raw/channels/<handle>.json
Note  : already done. Re-running rebuilds channels_verified.csv from the input file,
        so any columns you added by hand to channels_verified.csv would be lost.
"""
import pandas as pd
from googleapiclient.errors import HttpError

from common import YT, CHANNELS_IN, CHANNELS_OUT, RAW_CHANNELS, save_json, file_name


def verify(handle, draft_id):
    """Look up one handle. Returns (raw API response, dict of columns to fill)."""
    res = YT.channels().list(part="snippet,contentDetails,statistics", forHandle=handle).execute()
    if not res.get("items"):
        return None, {"api_verification_status": "NOT_FOUND"}

    ch = res["items"][0]
    snippet, stats = ch["snippet"], ch.get("statistics", {})
    if not draft_id:
        status = "NEW_ID"
    elif draft_id == ch["id"]:
        status = "MATCH"
    else:
        status = "MISMATCH"

    return res, {
        "verified_channel_id": ch["id"],
        "api_returned_name": snippet["title"].strip(),
        "api_subscriber_count": stats.get("subscriberCount", ""),
        "api_published_at": snippet["publishedAt"],
        "api_country": snippet.get("country", ""),
        "uploads_playlist_id": ch["contentDetails"]["relatedPlaylists"]["uploads"],
        "api_verification_status": status,
    }


channels = pd.read_csv(CHANNELS_IN, dtype=str).fillna("")

for i, row in channels.iterrows():
    handle = row["channel_handle"].strip()
    try:
        raw, result = verify(handle, row["previous_draft_channel_id_unverified"].strip())
    except HttpError as e:
        raw, result = None, {"api_verification_status": "ERROR"}
        print(f"{handle}: API error {e}")

    for column, value in result.items():
        channels.at[i, column] = value
    if raw:
        save_json(RAW_CHANNELS / f"{file_name(handle)}.json", raw)

channels.to_csv(CHANNELS_OUT, index=False)
print(channels["api_verification_status"].value_counts())