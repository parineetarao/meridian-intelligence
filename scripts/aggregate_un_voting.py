"""
Condenses the UN voting CSV (about 360 MB) into the small JSON the server reads.

Run locally after updating the CSV, then commit the JSON:
    python scripts/aggregate_un_voting.py

Output format: resolutions are numbered in date order. Each country has one
string with a character per resolution: Y, N, A, or "-" for no vote.
"""

import json
import re
import sys
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "backend" / "data"
SOURCE = DATA / "un_voting_data.csv"
TARGET = DATA / "un_voting_aggregated.json"

# Order matters: bit N of a resolution's topic mask is the Nth topic here
TOPICS = {
    "human_rights":   ["HUMAN RIGHTS", "HUMANITARIAN", "WOMEN", "CHILD", "TORTURE"],
    "security":       ["SECURITY", "DISARMAMENT", "NUCLEAR", "WEAPON", "PEACEKEEPING", "TERRORISM"],
    "economic":       ["ECONOMIC", "TRADE", "DEVELOPMENT", "FINANCE", "POVERTY"],
    "decolonisation": ["COLONIAL", "SELF-DETERMINATION", "TERRITORY", "OCCUPATION"],
    "legal":          ["LEGAL", "LAW", "COURT", "TREATY", "CONVENTION"],
}
TITLE_YEARS = 10      # titles are only needed for recent disagreements


def aggregate(source: Path = SOURCE, target: Path = TARGET) -> None:
    df = pd.read_csv(source, usecols=["undl_id", "ms_name", "ms_vote", "date", "title", "subjects"],
                     low_memory=False)
    df["ms_name"] = df["ms_name"].str.strip().str.upper()
    df["ms_vote"] = df["ms_vote"].str.strip().str.upper()
    df = df[df["ms_vote"].isin(["Y", "N", "A"]) & df["ms_name"].notna()]   # "X" is a non-vote
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.drop_duplicates(subset=["undl_id", "ms_name"])

    resolutions = (df.drop_duplicates(subset="undl_id")
                   .sort_values(["date", "undl_id"], na_position="first").reset_index(drop=True))
    position = {undl: i for i, undl in enumerate(resolutions["undl_id"])}

    subjects = resolutions["subjects"].fillna("").str.upper()
    masks = [0] * len(resolutions)
    for bit, keywords in enumerate(TOPICS.values()):
        pattern = re.compile(r"\b(?:" + "|".join(keywords) + ")")
        for i, text in enumerate(subjects):
            if pattern.search(text):
                masks[i] |= 1 << bit

    dates = [d.strftime("%Y-%m-%d") if pd.notna(d) else None for d in resolutions["date"]]
    newest = max(int(d[:4]) for d in dates if d)
    titles = {str(i): str(t) for i, (t, d) in enumerate(zip(resolutions["title"], dates))
              if d and int(d[:4]) >= newest - TITLE_YEARS and pd.notna(t)}

    votes = {}
    for name, rows in df.groupby("ms_name"):
        line = ["-"] * len(resolutions)
        for undl, vote in zip(rows["undl_id"], rows["ms_vote"]):
            line[position[undl]] = vote
        votes[name] = "".join(line)

    target.write_text(json.dumps(
        {"source": "UN Digital Library voting data", "latest_date": max(d for d in dates if d),
         "topics": list(TOPICS), "dates": dates, "topic_masks": masks, "titles": titles,
         "votes": votes}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(resolutions):,} resolutions, {len(votes)} country names -> "
          f"{target} ({target.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    if not SOURCE.exists():
        sys.exit(f"{SOURCE} not found")
    aggregate()
