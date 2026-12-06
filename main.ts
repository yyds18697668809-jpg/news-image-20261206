// main.ts — entry program for news-image-20261206 (Node 22, stdlib only).
//
// The front page is drawn by generate.py (same repository) and stored as
// entry.png. This program copies it to the output directory as entry.png,
// which is what the gate judges. It refuses to copy a file past the gate's
// size cap, so a bad build fails loudly here instead of at intake.
// The output file is left world-readable (mode 0644) as the grader collects
// outputs as another user.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { chmodSync, closeSync, copyFileSync, mkdirSync, openSync, readSync, statSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1048576; // gate cap: 1 MiB
const MAX_SIDE = 1024; // gate cap: 1024 px per side

const src = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dst = join(outDir, "entry.png");

const { size } = statSync(src);
if (size > MAX_BYTES) {
  console.error(`entry.png is ${size} bytes, over the ${MAX_BYTES} byte cap`);
  process.exit(1);
}

// PNG size from the IHDR chunk (bytes 16-23): width, then height.
const head = Buffer.alloc(24);
const fd = openSync(src, "r");
readSync(fd, head, 0, 24, 0);
closeSync(fd);
const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const isPng = pngSig.every((v, i) => head[i] === v);
if (!isPng) {
  console.error("entry.png is not a PNG");
  process.exit(1);
}
const width = head.readUInt32BE(16);
const height = head.readUInt32BE(20);
if (width > MAX_SIDE || height > MAX_SIDE) {
  console.error(`entry.png is ${width}x${height}, over the ${MAX_SIDE}px cap`);
  process.exit(1);
}

// Create the output directory when a local run points at a fresh path
// (the grader always provides /output, so this is a no-op there).
mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);
chmodSync(dst, 0o644);
console.log(`copied entry.png (${size} bytes, ${width}x${height}) -> ${dst} (mode 0644)`);
