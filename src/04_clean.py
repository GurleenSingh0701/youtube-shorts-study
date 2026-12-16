"""Step 4: clean the video table and build a channel summary.

Input : data/clean/videos.parquet, config/channels_verified.csv
Output: data/clean/videos_clean.parquet  (active channels only, all flags kept)
        data/clean/channels_clean.csv    (all 40 channels with rule results)
"""
from pathlib import Path

import isodate
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
VIDEOS_IN = ROOT / "data/clean/videos.parquet"
CHANNELS_IN = ROOT / "config/channels_verified.csv"
VIDEOS_OUT = ROOT / "data/clean/videos_clean.parquet"
CHANNELS_OUT = ROOT / "data/clean/channels_clean.csv"

SHORTS_3MIN_DATE = pd.Timestamp("2024-10-15", tz="UTC")  # Shorts up to 3 min from this date
MAIN_WINDOW_END = pd.Timestamp("2026-06-30 23:59:59", tz="UTC")  # before the 2026 view-count change


def size_group(subs):
    if subs >= 1_000_000:
        return "large"
    return "mid" if subs >= 100_000 else "small"


def clean_videos(videos, subs_by_channel):
    """Video-level: types, broken rows, Shorts label, flags and metrics."""
    v = videos.rename(columns={"is_live": "live_or_premiere"})
    v["duration_sec"] = v["duration_iso"].map(
        lambda x: isodate.parse_duration(x).total_seconds() if isinstance(x, str) else 0
    )
    v["published_at"] = pd.to_datetime(v["published_at"], utc=True, format="ISO8601")
    v["collected_at"] = pd.to_datetime(v["collected_at"], utc=True, format="ISO8601")
    v["publish_month"] = v["published_at"].dt.strftime("%Y-%m")

    broken = v["duration_sec"] == 0
    v = v[~broken].copy()

    # Shorts: hidden playlist label, length rule as fallback when the playlist failed
    v["short_rule"] = v["duration_sec"] <= v["published_at"].ge(SHORTS_3MIN_DATE).map({True: 180, False: 60})
    v["is_short_final"] = v["is_short"].where(v["shorts_playlist_ok"], v["short_rule"])

    # Flags (filter on these in SQL; no rows are deleted here)
    v["age_days"] = (v["collected_at"] - v["published_at"]).dt.total_seconds() / 86400
    v["too_new"] = v["age_days"] < 7
    v["in_main_window"] = v["published_at"] <= MAIN_WINDOW_END

    # Metrics (missing stays missing, never 0)
    v["views_per_day"] = v["view_count"] / v["age_days"]
    v["subscribers"] = v["channel_id"].map(subs_by_channel)
    v["views_per_day_per_1k_subs"] = v["views_per_day"] / v["subscribers"] * 1000
    views = v["view_count"].astype("Float64").where(v["view_count"] > 0)
    v["engagement_rate"] = (v["like_count"] + v["comment_count"]) / views

    stats = {"broken": int(broken.sum()),
             "label_disagreement": int((v["is_short"] != v["short_rule"]).sum())}
    return v, stats


def summarise_channels(channels, v):
    """Channel-level: activity rule, Shorts group, first Short and starter rule."""
    by_channel = v.groupby("channel_id")

    in_2026 = v[(v["published_at"] >= "2026-01-01") & (v["published_at"] < "2026-12-01")]
    recent = v[v["published_at"] >= "2025-01-01"]
    first_short = v[v["is_short_final"]].groupby("channel_id")["published_at"].min()
    first_long = v[~v["is_short_final"]].groupby("channel_id")["published_at"].min()

    c = channels.set_index("channel_id")
    c["videos"] = by_channel.size()
    c["active_months_2026"] = in_2026.groupby("channel_id")["publish_month"].nunique()
    c["active_months_2026"] = c["active_months_2026"].fillna(0).astype(int)
    c["active_2026"] = c["active_months_2026"] >= 9

    c["shorts_share_2025_26"] = recent.groupby("channel_id")["is_short_final"].mean().round(3)
    c["shorts_group"] = pd.cut(c["shorts_share_2025_26"], [-1, 0.05, 0.30, 1.01],
                               right=False, labels=["low", "medium", "high"])

    # NOTE: data starts 2022, so this is the first Short *since 2022*.
    # Check starters against the full Shorts playlist before trusting them.
    c["first_short_date"] = first_short
    c["first_long_date"] = first_long
    c["pre_short_long_months"] = ((first_short - first_long).dt.days / 30.44).round(1)
    c["is_starter"] = (c["first_short_date"].dt.year >= 2023) & (c["pre_short_long_months"] >= 6)

    c["size_group"] = c["subscribers"].map(size_group)
    return c.reset_index()


def main():
    channels = pd.read_csv(CHANNELS_IN).rename(columns={
        "verified_channel_id": "channel_id",
        "api_subscriber_count": "subscribers",
        "language_candidate": "language",
    })[["channel_id", "channel_handle", "name", "subscribers", "language", "api_published_at"]]

    videos = pd.read_parquet(VIDEOS_IN)
    v, stats = clean_videos(videos, channels.set_index("channel_id")["subscribers"])
    c = summarise_channels(channels, v)

    active_ids = c.loc[c["active_2026"], "channel_id"]
    v_clean = v[v["channel_id"].isin(active_ids)]
    v_clean.to_parquet(VIDEOS_OUT, index=False)
    c.to_csv(CHANNELS_OUT, index=False)

    active = c[c["active_2026"]]
    print(f"Rows at start            : {len(videos)}")
    print(f"Dropped broken (0 length): {stats['broken']}")
    print(f"Dropped inactive channels: {len(v) - len(v_clean)} rows, "
          f"{(~c['active_2026']).sum()} channels -> {sorted(c.loc[~c['active_2026'], 'channel_handle'])}")
    print(f"Final rows               : {len(v_clean)} from {len(active)} channels")
    print(f"Playlist vs rule disagree: {stats['label_disagreement']}")
    print(f"Too new (<7 days)        : {v_clean['too_new'].sum()}")
    print(f"Size groups (active)     : {active['size_group'].value_counts().to_dict()}")
    print(f"Shorts groups (active)   : {active['shorts_group'].value_counts().to_dict()}")
    print(f"Starters (active)        : {active['is_starter'].sum()} -> "
          f"{sorted(active.loc[active['is_starter'], 'channel_handle'])}")


if __name__ == "__main__":
    main()