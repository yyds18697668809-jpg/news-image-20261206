// The World in One Day — Sunday 6 December 2026.
// Runtime entry point: runs the in-repo generator (Python + Pillow) and
// writes the finished 1024x1024 front page to /output/entry.png.
// No network, no clock, no randomness: two runs produce identical bytes.

import { execFileSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const generator = join(here, "generate.py");
const outPath = process.argv[2] ?? "/output/entry.png";

const outDir = dirname(outPath);
if (!existsSync(outDir)) {
  mkdirSync(outDir, { recursive: true });
}

// Generate the front page. The generator is deterministic: same input,
// same bytes, every run. It reads nothing from the network and no clock.
execFileSync("python3", [generator, outPath], {
  cwd: here,
  stdio: "inherit",
});

// Verify the output is a 1024x1024 PNG before handing it to the grader.
const buf = readFileSync(outPath);
const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!buf.subarray(0, 8).equals(pngSig)) {
  throw new Error("output is not a PNG file");
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`expected 1024x1024, got ${width}x${height}`);
}
if (buf.length > 1024 * 1024) {
  throw new Error(`output ${buf.length} bytes exceeds the 1 MiB limit`);
}
chmodSync(outPath, 0o644);

const mode = (statSync(outPath).mode & 0o777).toString(8);
console.log(`wrote ${outPath} (${buf.length} bytes, 1024x1024 PNG, mode ${mode})`);
