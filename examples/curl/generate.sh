#!/usr/bin/env bash
# Generate with Wan 3.0 through the BudgetPixel API with curl + jq: quote, start, poll, download.
#   export BUDGETPIXEL_API_KEY=bpx_live_...      # https://budgetpixel.com/developers
#   ./generate.sh "your prompt"
set -euo pipefail
: "${BUDGETPIXEL_API_KEY:?Set BUDGETPIXEL_API_KEY (create a key at https://budgetpixel.com/developers)}"
API="https://api.budgetpixel.com/v1"
PROMPT="${1:?Usage: ./generate.sh \"your prompt\"}"
AUTH="Authorization: Bearer $BUDGETPIXEL_API_KEY"

BODY=$(jq -n --arg prompt "$PROMPT" '{prompt: $prompt, length_seconds: 5, resolution: "720p", aspect_ratio: "adaptive"}')

echo "Price: $(curl -sf -X POST "$API/cost" -H "$AUTH" -H "Content-Type: application/json" \
  -d "$(jq -c '. + {model: "wan-3.0-video"}' <<<"$BODY")" | jq -r .credits) credits"

ID=$(curl -sf -X POST "$API/videos/wan-3.0-video" -H "$AUTH" -H "Content-Type: application/json" -d "$BODY" | jq -r .id)
echo "Job $ID started"

while :; do
  sleep 10
  JOB=$(curl -sf "$API/videos/$ID" -H "$AUTH")
  STATUS=$(jq -r .status <<<"$JOB")
  echo "  $STATUS"
  case "$STATUS" in
    succeeded) break ;;
    failed|timeout) echo "Job $STATUS (failed jobs are not charged)"; exit 1 ;;
  esac
done

curl -sfL -o wan-3.0-video.mp4 "$(jq -r .video_url <<<"$JOB")"
echo "Saved wan-3.0-video.mp4"
