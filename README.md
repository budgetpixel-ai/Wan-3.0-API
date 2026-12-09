# Wan 3.0 API

<p align="center"><a href="https://budgetpixel.com/models/wan-3.0-video"><img src="https://cdn.budgetpixel.com/model-landing/wan-3.0-video/hero-og-b19bce22-35d8-4839-9411-e18329505c8d.jpg" alt="Wan 3.0 sample output" width="720"></a></p>

**Wan 3.0** is Alibaba's all-in-one video model. Call it from your own code with the [BudgetPixel API](https://budgetpixel.com/api). It makes text-to-video, image-to-video from a first and an optional last frame, and reference-to-video from up to 10 images, 5 video clips and 5 audio clips, at any length from 2 to 30 seconds (30 fps, 480p to 1080p), with generated sound.

One API key, one credit balance, priced per second from **$0.06**, and failed jobs are never charged.

- **Endpoint:** `POST https://api.budgetpixel.com/v1/videos/wan-3.0-video`
- **Reference:** [Wan 3.0 API docs](https://docs.budgetpixel.com/api-reference/alibaba/generate-video-with-wan-30)
- **Try it in the browser first:** [Wan 3.0 on BudgetPixel](https://budgetpixel.com/models/wan-3.0-video)

## What you can do with it

- Text-to-video, up to 30 seconds in one take.
- Image-to-video from a first frame (`image`), optionally ending on `end_image`.
- Reference-to-video: up to 10 images, 5 video clips (15 s combined) and 5 audio clips (15 s combined). Address them in the prompt as "Image 1", "Video 1" and so on. Editing, effect replication and extension use reference videos.
- Reproducible results with `seed`; any aspect ratio, or `adaptive` to follow your inputs.

## Pricing

Prices as of December 2026. Live prices are on the [model page](https://budgetpixel.com/models/wan-3.0-video), and `POST /v1/cost` quotes any request exactly before you run it.

| Resolution | Credits per second | Per second | 5-second clip | 10-second clip |
|---|---|---|---|---|
| 480p | 60 | $0.06 | 300 credits ($0.30) | 600 credits ($0.60) |
| 720p | 120 | $0.12 | 600 credits ($0.60) | 1,200 credits ($1.20) |
| 1080p | 240 | $0.24 | 1,200 credits ($1.20) | 2,400 credits ($2.40) |

1,000 credits = $1 at the credit-pack rate. Every paid plan includes API access and monthly credits, from $10 a month ([plans](https://budgetpixel.com/pricing)). Reference-video input seconds bill at the same per-second rate as the output; reference images and audio are free. Input video plus output must stay within 30 seconds. Wan 3.0 Prime (`wan-3.0-video-prime`) is the higher tier: 85 / 170 / 340 credits per second.

## Quickstart

1. Create an API key in the [developer console](https://budgetpixel.com/developers). The API is included with every paid plan.
2. Export it:

   ```bash
   export BUDGETPIXEL_API_KEY=bpx_live_...
   ```

3. Start a job. The call returns a job `id` right away; the video is not in this response.

   ```bash
   curl -X POST https://api.budgetpixel.com/v1/videos/wan-3.0-video \
     -H "Authorization: Bearer $BUDGETPIXEL_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
     "prompt": "A red fox trots across a snowy meadow at sunrise, breath steaming in the cold air. Slow tracking shot, golden light. Sounds: crunching snow, distant birds.",
     "length_seconds": 5,
     "resolution": "720p",
     "aspect_ratio": "16:9"
   }'
   ```

4. Poll the job until `status` is `succeeded`. The result is in `video_url`.

   ```bash
   JOB_ID=...   # the id from step 3
   curl https://api.budgetpixel.com/v1/videos/$JOB_ID -H "Authorization: Bearer $BUDGETPIXEL_API_KEY"
   ```

Status moves through `pending`, `starting`, `processing` and `completing` to `succeeded`, `failed` or `timeout`. Output links are signed URLs valid for at least 6 hours (poll again for fresh ones), and the files are deleted 24 hours after the job was created, so download what you want to keep.

## Python and Node.js

Both scripts quote the price, start the job, wait for it and save the result. Local files passed as inputs are uploaded first through `POST /v1/uploads`.

```bash
pip install -r requirements.txt
python examples/python/generate.py "your prompt" --seconds 5 --resolution 720p

node examples/node/generate.mjs "your prompt"
```

- [`examples/python/generate.py`](examples/python/generate.py): requests, argparse, uploads, polling, download.
- [`examples/node/generate.mjs`](examples/node/generate.mjs): Node.js 18+, no dependencies.
- [`examples/curl/generate.sh`](examples/curl/generate.sh): curl + jq.

## More modes

### Image-to-video

Animate your own frame. `image` accepts a public URL, a data URI, raw base64 or a URL from `POST /v1/uploads`; add `end_image` to land on a last frame.

```bash
curl -X POST https://api.budgetpixel.com/v1/videos/wan-3.0-video \
  -H "Authorization: Bearer $BUDGETPIXEL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "prompt": "The camera slowly pulls back as the lanterns sway in the evening breeze. Sounds: wind chimes, crickets.",
  "image": "https://your-cdn.example/first-frame.jpg",
  "length_seconds": 5,
  "resolution": "720p"
}'
```

### Reference-to-video

Combine products, people and places. Refer to inputs by order in the prompt. Reference media cannot be combined with `image` / `end_image`.

```bash
curl -X POST https://api.budgetpixel.com/v1/videos/wan-3.0-video \
  -H "Authorization: Bearer $BUDGETPIXEL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "prompt": "Place the bottle from Image 1 on the marble counter from Image 2. The camera slowly orbits the bottle as morning light moves across it.",
  "reference_images": [
    "https://your-cdn.example/product.jpg",
    "https://your-cdn.example/kitchen.jpg"
  ],
  "length_seconds": 6,
  "resolution": "1080p"
}'
```

## Parameters

| Parameter | Type | Default / range | What it does |
|---|---|---|---|
| `prompt` (required) | string |  | Text description of the video, or the edit instruction when reference videos are supplied. |
| `aspect_ratio` | string | `adaptive` / `16:9` / `9:16` / `1:1` / `4:3` / `3:4`; default `"adaptive"` | Aspect ratio, honored in every mode (an explicit ratio reframes the output even with a first frame or reference media). |
| `end_image` | string |  | Optional last frame, used together with `image` (the first frame) to interpolate the video between the two frames. |
| `generate_audio` | boolean | default `true` | Generate audio with the video (default true; no price impact). |
| `image` | string |  | Optional first frame for image-to-video. |
| `length_seconds` | integer | default `5`; 2–30 | Output video length in seconds (2-30). |
| `reference_audios` | array of strings | up to 5 | Optional reference audio clips (up to 5; each 2-15s, 15s combined; WAV/MP3) that guide sound/voice. |
| `reference_images` | array of strings | up to 10 | Optional reference images (up to 10, free) that guide identity/style/scene in reference-to-video mode. |
| `reference_videos` | array of strings | up to 5 | Optional reference video clips (up to 5; each 2-15s, 15s combined; MP4/MOV, ≤50MB each) for editing, effect/camera replication, and extension. |
| `resolution` | string | `480p` / `720p` / `1080p`; default `"720p"` | Output resolution. |
| `seed` | integer |  | Seed for reproducible generation. |

The full schema, errors and limits are in the [API reference](https://docs.budgetpixel.com/api-reference/alibaba/generate-video-with-wan-30).

## Limits and errors

- Jobs are asynchronous: poll `GET /v1/videos/{id}` every 5 to 15 seconds.
- `401` means a missing or wrong key, `403` a plan or account restriction, `400` a bad request or a prompt blocked by moderation (not charged).
- `429` always carries `Retry-After` (seconds): the per-minute rate limit, the monthly spend limit you set in the console, or a full queue of running jobs.
- Inputs (`image`, `reference_images` and so on) take a public URL, a data URI, raw base64, or a URL returned by [`POST /v1/uploads`](https://docs.budgetpixel.com/api-reference/uploads/upload-input-media).

## FAQ

**How much does the Wan 3.0 API cost?**
From $0.06 per second; see the table above. You pay in credits at the same prices as the BudgetPixel web app, and only for jobs that succeed.

**Is there a free tier?**
There is no free API tier: the API comes with every paid plan, from $10 a month. A 5-second 480p clip costs 300 credits, about $0.30.

**Can I use Wan 3.0 from Claude, ChatGPT or Cursor instead of code?**
Yes, through the [BudgetPixel MCP server](https://budgetpixel.com/mcp): connect once and ask for a video in the chat, with the same credits.

**Is there a ComfyUI node?**
Yes: [ComfyUI-BudgetPixel](https://github.com/budgetpixel-ai/comfyui-budgetpixel).

**Which other models can I call with the same key?**
Over 70 image, video, music and sound models. See [the API page](https://budgetpixel.com/api) and [the docs](https://docs.budgetpixel.com/introduction).

## Learn more

- [Wan 3.0 on BudgetPixel](https://budgetpixel.com/models/wan-3.0-video)
- [Wan 3.0 API reference](https://docs.budgetpixel.com/api-reference/alibaba/generate-video-with-wan-30)
- [What is Wan 3.0? How to use it](https://budgetpixel.com/learn/what-is-wan-3-0)
- [Wan 3.0 Prime](https://budgetpixel.com/models/wan-3.0-video-prime)
- [BudgetPixel API: all models on one key](https://budgetpixel.com/learn/budgetpixel-api)

## License

The example code in this repository is MIT licensed. Wan 3.0 is a model by Alibaba; this repository shows how to call it through the BudgetPixel API.
