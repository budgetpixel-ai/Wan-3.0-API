// Generate with Wan 3.0 through the BudgetPixel API: quote the price, start the job, wait, download.
// Node.js 18+, no dependencies.
//
//   export BUDGETPIXEL_API_KEY=bpx_live_...      # https://budgetpixel.com/developers
//   node generate.mjs "your prompt"
import { writeFile } from "node:fs/promises";

const API = "https://api.budgetpixel.com/v1";
const MODEL = "wan-3.0-video";
const KIND = "videos"; // "videos" or "images"
const key = process.env.BUDGETPIXEL_API_KEY;
if (!key) {
  console.error("Set BUDGETPIXEL_API_KEY. Create a key at https://budgetpixel.com/developers");
  process.exit(1);
}
const prompt = process.argv[2];
if (!prompt) {
  console.error('Usage: node generate.mjs "your prompt"');
  process.exit(1);
}
const headers = { Authorization: `Bearer ${key}`, "Content-Type": "application/json" };

async function call(method, path, body) {
  const r = await fetch(`${API}${path}`, { method, headers, body: body ? JSON.stringify(body) : undefined });
  if (r.status === 429) throw new Error(`Rate limited or queue full: retry after ${r.headers.get("retry-after")} s`);
  if (!r.ok) throw new Error(`HTTP ${r.status}: ${await r.text()}`);
  return r.json();
}

const body = {"prompt": prompt, "length_seconds": 5, "resolution": "720p", "aspect_ratio": "adaptive"};

const quote = await call("POST", "/cost", { model: MODEL, ...body });
console.log(`Price: ${quote.credits} credits`);

const { id } = await call("POST", `/${KIND}/${MODEL}`, body);
console.log(`Job ${id} started`);

let job;
for (;;) {
  await new Promise((r) => setTimeout(r, 10000));
  job = await call("GET", `/${KIND}/${id}`);
  console.log(`  ${job.status}`);
  if (job.status === "succeeded") break;
  if (job.status === "failed" || job.status === "timeout") {
    throw new Error(`Job ${job.status}: ${job.error_message ?? job.error ?? ""} (failed jobs are not charged)`);
  }
}

const file = await fetch(job.video_url);
await writeFile("wan-3.0-video.mp4", Buffer.from(await file.arrayBuffer()));
console.log("Saved wan-3.0-video.mp4");
