#!/usr/bin/env python3
"""Generate with Wan 3.0 through the BudgetPixel API: quote the price, start the job, wait, download.

  export BUDGETPIXEL_API_KEY=bpx_live_...      # https://budgetpixel.com/developers
  python generate.py "your prompt" --seconds 5 --resolution 720p
"""
import argparse
import mimetypes
import os
import sys
import time

import requests

API = "https://api.budgetpixel.com/v1"
MODEL = "wan-3.0-video"
KIND = "videos"  # "videos" or "images"


def media(session, value):
    """Inputs take a URL, a data URI or base64. A local file is uploaded first (POST /v1/uploads)."""
    if value and os.path.isfile(value):
        with open(value, "rb") as f:
            mime = mimetypes.guess_type(value)[0] or "application/octet-stream"
            r = session.post(f"{API}/uploads", files={"file": (os.path.basename(value), f, mime)}, timeout=120)
        check(r)
        return r.json()["url"]
    return value


def check(r):
    if r.status_code == 429:
        sys.exit(f"Rate limited or queue full: retry after {r.headers.get('Retry-After', '?')} s. {r.text}")
    if r.status_code >= 400:
        sys.exit(f"HTTP {r.status_code}: {r.text}")


def main():
    p = argparse.ArgumentParser(description="Wan 3.0 via the BudgetPixel API")
    p.add_argument("prompt")
    p.add_argument("--seconds", type=int, default=5, help="length in seconds (2-30)")
    p.add_argument("--resolution", default="720p", choices=['480p', '720p', '1080p'])
    p.add_argument("--aspect-ratio", default="adaptive", choices=['adaptive', '16:9', '9:16', '1:1', '4:3', '3:4'])
    p.add_argument("--image", help="first frame: URL, data URI or local file")
    p.add_argument("--end-image", help="last frame (with --image): URL, data URI or local file")
    p.add_argument("--quote", action="store_true", help="only print the price, do not generate")
    p.add_argument("--out", default="wan-3.0-video.mp4", help="output file (or prefix for several images)")
    a = p.parse_args()

    key = os.environ.get("BUDGETPIXEL_API_KEY")
    if not key:
        sys.exit("Set BUDGETPIXEL_API_KEY. Create a key at https://budgetpixel.com/developers")
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {key}"

    body = {"prompt": a.prompt, "length_seconds": a.seconds, "resolution": a.resolution, "aspect_ratio": a.aspect_ratio}
    if a.image:
        body["image"] = media(s, a.image)
    if a.end_image:
        body["end_image"] = media(s, a.end_image)

    quote = s.post(f"{API}/cost", json={"model": MODEL, **body}, timeout=30)
    check(quote)
    print(f"Price: {quote.json()['credits']} credits")
    if a.quote:
        return

    r = s.post(f"{API}/{KIND}/{MODEL}", json=body, timeout=120)
    check(r)
    job_id = r.json()["id"]
    print(f"Job {job_id} started")

    while True:
        time.sleep(10)
        r = s.get(f"{API}/{KIND}/{job_id}", timeout=60)
        check(r)
        job = r.json()
        print(f"  {job['status']}")
        if job["status"] == "succeeded":
            break
        if job["status"] in ("failed", "timeout"):
            sys.exit(f"Job {job['status']}: {job.get('error_message') or job.get('error') or ''} (failed jobs are not charged)")

    with s.get(job["video_url"], stream=True, timeout=300) as v:
        v.raise_for_status()
        with open(a.out, "wb") as f:
            for chunk in v.iter_content(1 << 20):
                f.write(chunk)
    print(f"Saved {a.out}")


if __name__ == "__main__":
    main()
