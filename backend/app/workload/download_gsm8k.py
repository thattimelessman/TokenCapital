"""
OWNER: Mazhar
One-time helper to download the GSM8K test set locally.

Run this ONCE: python -m app.workload.download_gsm8k
It saves to data/gsm8k/test.jsonl, matching GSM8K_PATH in gsm8k_loader.py.

We download once and commit to using the local file for all experiments —
this keeps experiment runs reproducible and not dependent on network
availability every time someone runs the harness.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

GSM8K_TEST_URL = (
    "https://raw.githubusercontent.com/openai/grade-school-math/"
    "master/grade_school_math/data/test.jsonl"
)
DEST_PATH = Path("data/gsm8k/test.jsonl")


def download():
    DEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DEST_PATH.exists():
        print(f"Already downloaded at {DEST_PATH}. Delete it first if you want to re-fetch.")
        return

    print(f"Downloading GSM8K test set from {GSM8K_TEST_URL} ...")
    urllib.request.urlretrieve(GSM8K_TEST_URL, DEST_PATH)
    print(f"Saved to {DEST_PATH}")


if __name__ == "__main__":
    download()
