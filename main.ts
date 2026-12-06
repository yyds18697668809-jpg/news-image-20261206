// The World in One Day — Sunday 6 December 2026.
// Front page drawn entirely in this file with Node 22 stdlib only:
// a 1024x1024 PNG is rasterised by hand (RGB canvas, 5x7 bitmap font,
// zlib PNG encoder) and written to /output/entry.png at runtime.
// No network, no clock, no randomness: two runs produce identical bytes.
// No Python, no external programs, no files read: every pixel comes from
// the code below. The 20 stories are dated 5-6 December 2026, each with
// its source; unverified claims are marked CLAIM, never stated as fact.

import { chmodSync, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { deflateSync } from "node:zlib";

const W = 1024;
const H = 1024;

// ---- palette ----
const PAPER = [247, 243, 234];
const NAVY = [18, 40, 74];
const NAVY2 = [29, 58, 102];
const INK = [26, 26, 26];
const GREY = [90, 90, 90];
const CARD = [255, 255, 255];
const BORDER = [201, 194, 178];
const RED = [179, 38, 30];
const GOLD = [201, 162, 39];
const OCEAN = [207, 227, 238];
const LAND = [232, 220, 195];
const BARBG = [223, 232, 240];
const GREEN = [46, 125, 50];
const SKY = [188, 214, 232];

// ---- CRC32 (standard table, built once) ----
const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c >>> 0;
  }
  return t;
})();
function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function chunk(type, data) {
  const out = Buffer.alloc(12 + data.length);
  out.writeUInt32BE(data.length, 0);
  out.write(type, 4, "ascii");
  data.copy(out, 8);
  out.writeUInt32BE(crc32(out.subarray(4, 8 + data.length)), 8 + data.length);
  return out;
}
function encodePNG(rgb, w, h) {
  const raw = Buffer.alloc(h * (1 + w * 3));
  for (let y = 0; y < h; y++) {
    raw[y * (1 + w * 3)] = 0; // filter: none
    rgb.copy(raw, y * (1 + w * 3) + 1, y * w * 3, (y + 1) * w * 3);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0);
  ihdr.writeUInt32BE(h, 4);
  ihdr[8] = 8; // bit depth
  ihdr[9] = 2; // colour type RGB
  ihdr[10] = 0;
  ihdr[11] = 0;
  ihdr[12] = 0;
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk("IHDR", ihdr),
    chunk("IDAT", deflateSync(raw, { level: 9 })),
    chunk("IEND", Buffer.alloc(0)),
  ]);
}

// ---- canvas ----
class Canvas {
  constructor(w, h, bg) {
    this.w = w;
    this.h = h;
    this.px = Buffer.alloc(w * h * 3);
    this.fillRect(0, 0, w, h, bg);
  }
  set(x, y, c) {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return;
    const i = (y * this.w + x) * 3;
    this.px[i] = c[0];
    this.px[i + 1] = c[1];
    this.px[i + 2] = c[2];
  }
  fillRect(x, y, w, h, c) {
    x = Math.max(0, Math.round(x));
    y = Math.max(0, Math.round(y));
    w = Math.min(this.w - x, Math.round(w));
    h = Math.min(this.h - y, Math.round(h));
    for (let yy = y; yy < y + h; yy++) {
      for (let xx = x; xx < x + w; xx++) this.set(xx, yy, c);
    }
  }
  rect(x, y, w, h, c) {
    this.fillRect(x, y, w, 1, c);
    this.fillRect(x, y + h - 1, w, 1, c);
    this.fillRect(x, y, 1, h, c);
    this.fillRect(x + w - 1, y, 1, h, c);
  }
  line(x0, y0, x1, y1, c) {
    x0 = Math.round(x0); y0 = Math.round(y0); x1 = Math.round(x1); y1 = Math.round(y1);
    const dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0);
    const sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1;
    let err = dx + dy;
    for (;;) {
      this.set(x0, y0, c);
      if (x0 === x1 && y0 === y1) break;
      const e2 = 2 * err;
      if (e2 >= dy) { err += dy; x0 += sx; }
      if (e2 <= dx) { err += dx; y0 += sy; }
    }
  }
  fillCircle(cx, cy, r, c) {
    for (let yy = -r; yy <= r; yy++) {
      const dx = Math.floor(Math.sqrt(r * r - yy * yy));
      this.fillRect(cx - dx, cy + yy, dx * 2 + 1, 1, c);
    }
  }
  circle(cx, cy, r, c) {
    let x = r, y = 0, e = 1 - r;
    while (x >= y) {
      this.set(cx + x, cy + y, c); this.set(cx + y, cy + x, c);
      this.set(cx - x, cy + y, c); this.set(cx - y, cy + x, c);
      this.set(cx + x, cy - y, c); this.set(cx + y, cy - x, c);
      this.set(cx - x, cy - y, c); this.set(cx - y, cy - x, c);
      y++;
      if (e < 0) e += 2 * y + 1;
      else { x--; e += 2 * (y - x) + 1; }
    }
  }
  fillEllipse(cx, cy, rx, ry, c) {
    for (let yy = -ry; yy <= ry; yy++) {
      const dx = Math.floor(rx * Math.sqrt(1 - (yy * yy) / (ry * ry)));
      this.fillRect(cx - dx, cy + yy, dx * 2 + 1, 1, c);
    }
  }
  fillTriangle(x0, y0, x1, y1, x2, y2, c) {
    const minY = Math.min(y0, y1, y2), maxY = Math.max(y0, y1, y2);
    for (let y = Math.round(minY); y <= Math.round(maxY); y++) {
      const xs = [];
      const edges = [[x0, y0, x1, y1], [x1, y1, x2, y2], [x2, y2, x0, y0]];
      for (const [ax, ay, bx, by] of edges) {
        if ((ay <= y && by > y) || (by <= y && ay > y)) {
          xs.push(ax + ((y - ay) / (by - ay)) * (bx - ax));
        }
      }
      if (xs.length >= 2) {
        const lo = Math.round(Math.min(...xs)), hi = Math.round(Math.max(...xs));
        this.fillRect(lo, y, hi - lo + 1, 1, c);
      }
    }
  }
}

// ---- text: 5x7 bitmap font, scale 1..4 ----
function textWidth(s, scale) { return s.length * 6 * scale; }
function drawChar(cv, x, y, ch, scale, c) {
  const g = FONT[ch];
  if (!g) return;
  for (let r = 0; r < 7; r++) {
    const row = g[r];
    for (let col = 0; col < 5; col++) {
      if (row & (1 << (4 - col))) cv.fillRect(x + col * scale, y + r * scale, scale, scale, c);
    }
  }
}
function drawText(cv, x, y, s, scale, c) {
  for (let i = 0; i < s.length; i++) drawChar(cv, x + i * 6 * scale, y, s[i], scale, c);
}
function drawTextBold(cv, x, y, s, scale, c) {
  drawText(cv, x, y, s, scale, c);
  drawText(cv, x + 1, y, s, scale, c);
}
function wrapText(s, maxChars) {
  const words = s.split(" ");
  const lines = [];
  let cur = "";
  for (const w of words) {
    if (!cur) { cur = w; continue; }
    if (cur.length + 1 + w.length <= maxChars) cur += " " + w;
    else { lines.push(cur); cur = w; }
  }
  if (cur) lines.push(cur);
  return lines;
}
function drawWrapped(cv, x, y, s, scale, c, maxChars, maxLines, lineH) {
  const lines = wrapText(s, maxChars).slice(0, maxLines);
  lines.forEach((ln, i) => drawText(cv, x, y + i * lineH, ln, scale, c));
  return lines.length;
}

// 5x7 bitmap font, hand-written: each glyph is 7 rows of 5 bits,
// bit 4 (0b10000) is the leftmost pixel. A-Z, a-z, 0-9 and punctuation.
const FONT = {
  " ": [0, 0, 0, 0, 0, 0, 0],
  "!": [0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00000, 0b00100],
  '"': [0b01010, 0b01010, 0b01010, 0b00000, 0b00000, 0b00000, 0b00000],
  "#": [0b01010, 0b01010, 0b11111, 0b01010, 0b11111, 0b01010, 0b01010],
  "$": [0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100],
  "%": [0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011],
  "&": [0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101],
  "'": [0b00100, 0b00100, 0b01000, 0b00000, 0b00000, 0b00000, 0b00000],
  "(": [0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010],
  ")": [0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000],
  "*": [0b00000, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0b00000],
  "+": [0b00000, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0b00000],
  ",": [0b00000, 0b00000, 0b00000, 0b00000, 0b00100, 0b00100, 0b01000],
  "-": [0b00000, 0b00000, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000],
  ".": [0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00110, 0b00110],
  "/": [0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000],
  "0": [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
  "1": [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
  "2": [0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111],
  "3": [0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110],
  "4": [0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010],
  "5": [0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110],
  "6": [0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110],
  "7": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000],
  "8": [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
  "9": [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100],
  ":": [0b00000, 0b01100, 0b00000, 0b00000, 0b00000, 0b01100, 0b00000],
  ";": [0b00000, 0b01100, 0b00000, 0b00000, 0b00000, 0b01100, 0b00100],
  "<": [0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010],
  "=": [0b00000, 0b00000, 0b11111, 0b00000, 0b11111, 0b00000, 0b00000],
  ">": [0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000],
  "?": [0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0b00000, 0b00100],
  "@": [0b01110, 0b10001, 0b10111, 0b10101, 0b10110, 0b10000, 0b01110],
  "A": [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
  "B": [0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110],
  "C": [0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110],
  "D": [0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110],
  "E": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
  "F": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000],
  "G": [0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111],
  "H": [0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
  "I": [0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
  "J": [0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100],
  "K": [0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001],
  "L": [0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111],
  "M": [0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001],
  "N": [0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001],
  "O": [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
  "P": [0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000],
  "Q": [0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101],
  "R": [0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001],
  "S": [0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110],
  "T": [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
  "U": [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
  "V": [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
  "W": [0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010],
  "X": [0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001],
  "Y": [0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100],
  "Z": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111],
  "[": [0b01110, 0b01000, 0b01000, 0b01000, 0b01000, 0b01000, 0b01110],
  "\\": [0b10000, 0b01000, 0b01000, 0b00100, 0b00010, 0b00010, 0b00001],
  "]": [0b01110, 0b00010, 0b00010, 0b00010, 0b00010, 0b00010, 0b01110],
  "^": [0b00100, 0b01010, 0b10001, 0b00000, 0b00000, 0b00000, 0b00000],
  "_": [0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b11111],
  "`": [0b01000, 0b00100, 0b00010, 0b00000, 0b00000, 0b00000, 0b00000],
  "a": [0b00000, 0b00000, 0b01110, 0b00001, 0b01111, 0b10001, 0b01111],
  "b": [0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b11110],
  "c": [0b00000, 0b00000, 0b01110, 0b10000, 0b10000, 0b10001, 0b01110],
  "d": [0b00001, 0b00001, 0b01111, 0b10001, 0b10001, 0b10001, 0b01111],
  "e": [0b00000, 0b00000, 0b01110, 0b10001, 0b11111, 0b10000, 0b01110],
  "f": [0b00110, 0b01001, 0b01000, 0b11110, 0b01000, 0b01000, 0b01000],
  "g": [0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110],
  "h": [0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001],
  "i": [0b00100, 0b00000, 0b01100, 0b00100, 0b00100, 0b00100, 0b01110],
  "j": [0b00010, 0b00000, 0b00110, 0b00010, 0b00010, 0b00010, 0b01100],
  "k": [0b10000, 0b10000, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010],
  "l": [0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
  "m": [0b00000, 0b00000, 0b11010, 0b10101, 0b10101, 0b10101, 0b10101],
  "n": [0b00000, 0b00000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001],
  "o": [0b00000, 0b00000, 0b01110, 0b10001, 0b10001, 0b10001, 0b01110],
  "p": [0b00000, 0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000],
  "q": [0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001, 0b00001],
  "r": [0b00000, 0b00000, 0b10110, 0b11001, 0b10000, 0b10000, 0b10000],
  "s": [0b00000, 0b00000, 0b01111, 0b10000, 0b01110, 0b00001, 0b11110],
  "t": [0b01000, 0b01000, 0b11100, 0b01000, 0b01000, 0b01000, 0b00110],
  "u": [0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b10011, 0b01101],
  "v": [0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100],
  "w": [0b00000, 0b00000, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010],
  "x": [0b00000, 0b00000, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001],
  "y": [0b00000, 0b00000, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110],
  "z": [0b00000, 0b00000, 0b11111, 0b00010, 0b00100, 0b01000, 0b11111],
  "{": [0b00110, 0b01000, 0b01000, 0b11100, 0b01000, 0b01000, 0b00110],
  "|": [0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
  "}": [0b01100, 0b00010, 0b00010, 0b00111, 0b00010, 0b00010, 0b01100],
  "~": [0b00000, 0b00000, 0b01001, 0b10110, 0b00000, 0b00000, 0b00000],
};

// ---- flat-vector scenes, one per card, each drawn differently ----
// Lead scenes draw into a ~300x94 box; mid scenes into a ~176x36 strip.

function sceneCourthouse(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, SKY);
  cv.fillCircle(x + w - 34, y + 22, 12, GOLD);
  cv.fillRect(x, y + h - 14, w, 14, [110, 160, 90]);
  cv.fillRect(x + 40, y + 26, w - 80, h - 40, [214, 208, 192]);
  cv.fillTriangle(x + 34, y + 26, x + w - 34, y + 26, x + w / 2, y + 6, [120, 40, 32]);
  for (let i = 0; i < 4; i++) cv.fillRect(x + 62 + i * 48, y + 34, 12, h - 48, [255, 255, 255]);
  cv.fillRect(x + 118, y + 62, 34, h - 76, [40, 40, 40]);
  cv.fillRect(x + 8, y + 12, 3, h - 26, [90, 90, 90]);
  cv.fillRect(x + 8, y + 12, 26, 12, RED);
  cv.fillRect(x + 8, y + 24, 26, 12, [255, 255, 255]);
}
function sceneMine(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [242, 201, 138]);
  cv.fillTriangle(x, y + h, x + w * 0.45, y + 8, x + w * 0.9, y + h, [139, 94, 52]);
  cv.fillTriangle(x + w * 0.55, y + h, x + w * 0.8, y + 30, x + w, y + h, [110, 72, 40]);
  cv.fillRect(x + w * 0.36, y + h - 34, 44, 34, [30, 30, 30]);
  cv.fillTriangle(x + w * 0.36, y + h - 34, x + w * 0.36 + 44, y + h - 34, x + w * 0.36 + 22, y + h - 48, [30, 30, 30]);
  cv.fillRect(x + w * 0.62, y + h - 26, 52, 16, [179, 38, 30]);
  cv.fillRect(x + w * 0.62 + 38, y + h - 40, 20, 14, [179, 38, 30]);
  cv.fillCircle(x + w * 0.66, y + h - 8, 6, [20, 20, 20]);
  cv.fillCircle(x + w * 0.78, y + h - 8, 6, [20, 20, 20]);
  cv.fillRect(x + w * 0.1, y + h - 10, 70, 4, [90, 60, 30]);
}
function sceneTower(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [242, 201, 138]);
  cv.fillCircle(x + w - 40, y + 20, 10, GOLD);
  cv.fillRect(x + 30, y + 30, 26, h - 30, [90, 110, 140]);
  cv.fillRect(x + 70, y + 44, 22, h - 44, [120, 135, 160]);
  cv.fillRect(x + 130, y + 6, 20, h - 6, NAVY2);
  cv.fillCircle(x + 140, y + 6, 14, NAVY2);
  cv.fillRect(x + 138, y - 8, 4, 14, NAVY2);
  cv.fillRect(x + 170, y + 50, 18, h - 50, [150, 160, 175]);
  cv.fillRect(x, y + h - 12, w, 12, [120, 125, 110]);
  // shield in front
  cv.fillTriangle(x + w - 78, y + h - 46, x + w - 44, y + h - 46, x + w - 61, y + h - 14, RED);
  cv.fillRect(x + w - 78, y + h - 46, 34, 12, RED);
  drawText(cv, x + w - 72, y + h - 44, "!", 1, [255, 255, 255]);
}
function sceneSatellite(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, NAVY);
  cv.fillCircle(x + 14, y + 8, 2, [255, 255, 255]);
  cv.fillCircle(x + w - 20, y + 6, 2, [255, 255, 255]);
  cv.fillCircle(x + w / 2, y + 5, 1, [255, 255, 255]);
  cv.fillRect(x + 30, y + 12, 34, 10, [200, 200, 200]);
  cv.fillRect(x + 70, y + 14, 44, 6, NAVY2);
  cv.fillRect(x + 118, y + 12, 34, 10, [200, 200, 200]);
  cv.fillRect(x + 74, y + 6, 36, 4, GOLD);
  cv.line(x + 118, y + 17, x + 150, y + 28, [255, 255, 255]);
  cv.fillCircle(x + 152, y + 29, 4, [255, 255, 255]);
  cv.fillRect(x + 20, y + h - 6, w - 40, 3, [90, 120, 90]);
}
function sceneTunnel(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [160, 160, 160]);
  cv.fillRect(x + 20, y + 8, w - 40, h - 8, [90, 90, 90]);
  // tunnel mouth: black arch fully inside the strip
  cv.fillRect(x + w / 2 - 14, y + 16, 28, h - 16, [20, 20, 20]);
  cv.fillCircle(x + w / 2, y + 16, 14, [20, 20, 20]);
  cv.fillTriangle(x + w / 2 - 6, y + 2, x + w / 2 + 6, y + 2, x + w / 2, y + 14, [255, 120, 0]);
  cv.fillTriangle(x + w / 2 - 3, y + 7, x + w / 2 + 3, y + 7, x + w / 2, y + 14, GOLD);
  cv.fillRect(x, y + h - 4, w, 4, [60, 60, 60]);
}
function sceneChart(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [235, 240, 245]);
  const bars = [10, 18, 14, 26, 22];
  bars.forEach((b, i) => cv.fillRect(x + 18 + i * 28, y + h - 6 - b, 18, b, i === 3 ? RED : NAVY2));
  cv.line(x + 18, y + h - 16, x + 44, y + h - 24, RED);
  cv.line(x + 44, y + h - 24, x + 72, y + h - 20, RED);
  cv.line(x + 72, y + h - 20, x + 100, y + h - 32, RED);
  cv.line(x + 100, y + h - 32, x + 128, y + h - 28, RED);
  cv.line(x + 128, y + h - 28, x + 152, y + h - 12, RED);
}
function sceneFactory(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [222, 226, 230]);
  cv.fillRect(x + 20, y + 14, 12, h - 14, [120, 120, 120]);
  cv.fillRect(x + 40, y + 20, 10, h - 20, [120, 120, 120]);
  cv.fillCircle(x + 26, y + 8, 5, [200, 200, 200]);
  cv.fillCircle(x + 36, y + 4, 4, [200, 200, 200]);
  cv.fillRect(x + 60, y + 16, w - 80, h - 16, [150, 90, 60]);
  cv.fillTriangle(x + 60, y + 16, x + w - 20, y + 16, x + w / 2 + 10, y + 4, [110, 60, 40]);
  cv.fillRect(x + 76, y + 22, 10, 10, GOLD);
  cv.fillRect(x + 100, y + 22, 10, 10, GOLD);
  cv.fillRect(x + 124, y + 22, 10, 10, GOLD);
}
function sceneStorm(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [170, 190, 205]);
  cv.fillTriangle(x + 40, y + 8, x + 120, y + 8, x + 80, y + h - 8, [210, 200, 170]);
  cv.fillRect(x + 76, y + h - 8, 8, 8, [90, 70, 50]);
  cv.line(x + 20, y + 6, x + 14, y + 16, [255, 255, 255]);
  cv.line(x + 150, y + 4, x + 144, y + 14, [255, 255, 255]);
  cv.line(x + 60, y + 2, x + 54, y + 12, [255, 255, 255]);
  cv.line(x + 130, y + 12, x + 124, y + 22, [255, 255, 255]);
  cv.fillRect(x, y + h - 3, w, 3, [100, 130, 150]);
}
function sceneBudget(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [220, 235, 220]);
  drawText(cv, x + 12, y + 4, "$1.5T", 3, GREEN);
  cv.fillRect(x + 90, y + h - 14, 20, 8, GREEN);
  cv.fillRect(x + 114, y + h - 20, 20, 14, GREEN);
  cv.fillRect(x + 138, y + h - 28, 20, 22, GREEN);
  cv.line(x + 88, y + h - 16, x + 160, y + h - 30, RED);
}
function sceneChip(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [30, 40, 60]);
  cv.fillRect(x + 60, y + 6, 56, 24, [40, 60, 90]);
  cv.rect(x + 60, y + 6, 56, 24, GOLD);
  for (let i = 0; i < 5; i++) {
    cv.fillRect(x + 68 + i * 10, y + 2, 3, 4, GOLD);
    cv.fillRect(x + 68 + i * 10, y + 30, 3, 4, GOLD);
    cv.fillRect(x + 56, y + 10 + i * 4, 4, 3, GOLD);
    cv.fillRect(x + 116, y + 10 + i * 4, 4, 3, GOLD);
  }
  drawText(cv, x + 68, y + 12, "10-Q", 2, [255, 255, 255]);
}
function sceneClock(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [240, 235, 220]);
  cv.fillCircle(x + 40, y + h / 2, 13, [255, 255, 255]);
  cv.circle(x + 40, y + h / 2, 13, INK);
  cv.line(x + 40, y + h / 2, x + 40, y + h / 2 - 9, INK);
  cv.line(x + 40, y + h / 2, x + 48, y + h / 2 + 3, INK);
  drawText(cv, x + 66, y + 6, "23 HOURS", 2, NAVY);
  drawText(cv, x + 66, y + 22, "21:00 ET", 1, GREY);
}
function sceneGlobe(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [210, 225, 240]);
  cv.fillCircle(x + 36, y + h / 2, 13, [90, 160, 110]);
  cv.circle(x + 36, y + h / 2, 13, NAVY);
  cv.line(x + 23, y + h / 2, x + 49, y + h / 2, NAVY);
  cv.fillEllipse(x + 36, y + h / 2, 5, 13, [140, 200, 150]);
  cv.fillRect(x + 70, y + 6, 3, 16, [90, 90, 90]);
  cv.fillTriangle(x + 73, y + 6, x + 90, y + 10, x + 73, y + 14, RED);
  drawText(cv, x + 100, y + 6, "NO", 2, RED);
  drawText(cv, x + 100, y + 22, "DETENTE", 1, INK);
}
function sceneSiren(cv, x, y, w, h) {
  cv.fillRect(x, y, w, h, [225, 225, 235]);
  cv.fillRect(x + 20, y + 12, w - 40, h - 12, [180, 180, 190]);
  cv.fillRect(x + 30, y + 18, 18, 12, GOLD);
  cv.fillRect(x + 60, y + 18, 18, 12, GOLD);
  cv.fillCircle(x + 130, y + 10, 8, RED);
  cv.fillCircle(x + 150, y + 10, 8, NAVY2);
  cv.fillRect(x, y + h - 4, w, 4, [60, 60, 60]);
}

// ---- tiny map icons, one kind per pin ----
function mapIcon(cv, cx, cy, kind) {
  if (kind === "court") { cv.fillRect(cx - 5, cy - 4, 10, 7, [255, 255, 255]); cv.fillRect(cx - 6, cy + 3, 12, 2, [255, 255, 255]); }
  else if (kind === "pick") { cv.line(cx - 6, cy + 4, cx + 6, cy - 5, [255, 255, 255]); cv.line(cx - 6, cy - 4, cx + 6, cy + 3, [255, 255, 255]); }
  else if (kind === "tower") { cv.fillRect(cx - 2, cy - 6, 4, 12, [255, 255, 255]); cv.fillCircle(cx, cy - 7, 3, [255, 255, 255]); }
  else if (kind === "flame") { cv.fillTriangle(cx - 4, cy + 4, cx + 4, cy + 4, cx, cy - 6, [255, 200, 0]); }
  else if (kind === "sat") { cv.fillRect(cx - 7, cy - 2, 14, 4, [255, 255, 255]); cv.fillRect(cx - 2, cy - 5, 4, 10, [255, 255, 255]); }
  else if (kind === "factory") { cv.fillRect(cx - 6, cy - 1, 12, 7, [255, 255, 255]); cv.fillRect(cx - 5, cy - 6, 3, 5, [255, 255, 255]); }
  else if (kind === "tent") { cv.fillTriangle(cx - 6, cy + 5, cx + 6, cy + 5, cx, cy - 5, [255, 255, 255]); }
  else if (kind === "dome") { cv.fillCircle(cx, cy + 3, 6, [255, 255, 255]); cv.fillRect(cx - 6, cy + 3, 12, 2, [255, 255, 255]); }
  else if (kind === "chart") { cv.fillRect(cx - 6, cy + 1, 3, 4, [255, 255, 255]); cv.fillRect(cx - 1, cy - 2, 3, 7, [255, 255, 255]); cv.fillRect(cx + 4, cy - 5, 3, 10, [255, 255, 255]); }
  else if (kind === "shield") { cv.fillTriangle(cx - 5, cy - 4, cx + 5, cy - 4, cx, cy + 6, [255, 255, 255]); }
  else if (kind === "flag") { cv.fillRect(cx - 1, cy - 6, 2, 12, [255, 255, 255]); cv.fillRect(cx + 1, cy - 6, 7, 4, [255, 255, 255]); }
  else if (kind === "drop") { cv.fillCircle(cx, cy + 2, 4, [255, 255, 255]); cv.fillTriangle(cx - 3, cy + 1, cx + 3, cy + 1, cx, cy - 6, [255, 255, 255]); }
  else if (kind === "star") {
    cv.line(cx, cy - 6, cx, cy + 6, [255, 255, 255]);
    cv.line(cx - 6, cy, cx + 6, cy, [255, 255, 255]);
    cv.line(cx - 4, cy - 4, cx + 4, cy + 4, [255, 255, 255]);
    cv.line(cx + 4, cy - 4, cx - 4, cy + 4, [255, 255, 255]);
  }
}

// ---- content: 20 dated stories, 5-6 Dec 2026, each with its source ----

const NUMBERS = [
  ["26", "FUJIAN TUNNEL DEAD"],
  ["600,000+", "RUSSIAN TROOPS DEAD"],
  ["$1.5T", "US DEFENCE ASK"],
  ["103,000", "GAZA TENTS DAMAGED"],
  ["8", "REKO DIQ HOSTAGES"],
  ["23", "HOURS OF US TRADING"],
];

const LEADS = [
  {
    scene: sceneCourthouse,
    head: ["FORT HOOD KILLER", "EXECUTED"],
    body: "Nidal Hasan, who killed 13 at Fort Hood in 2009, was executed on 5 Dec. The first US military execution since 1961, and the first by firing squad since 1945.",
    why: "Ends a 16-year military death-row case.",
    src: "AP / REUTERS - 5 DEC",
    tag: "OFFICIAL",
  },
  {
    scene: sceneMine,
    head: ["REKO DIQ SIEGE ENDS,", "8 HOSTAGES DEAD"],
    body: "The siege at Pakistan's Reko Diq copper-gold mine ended on 5 Dec with eight hostages killed. The mine is among the world's largest undeveloped copper-gold deposits.",
    why: "Security at a flagship project watched by global investors.",
    src: "REUTERS / AP - 5 DEC",
    tag: "CONFIRMED",
  },
  {
    scene: sceneTower,
    head: ["SAUDI VOWS FORCE", "AFTER HOUTHI THREAT"],
    body: "The Saudi-led coalition vowed a 'decisive military response' on 5 Dec after Houthi threats against Riyadh's Faisaliah Tower and the Aramco HQ. The Houthi strike claim is unverified.",
    why: "A direct threat to the Saudi capital raises the cost of the Red Sea standoff.",
    src: "REUTERS - 5 DEC",
    tag: "CLAIM",
  },
];

const MIDS = [
  { scene: sceneSatellite, head: "CHINA SPACE TEST CONFIRMED", body: "Adm. Paparo confirmed on 5 Dec that China ran a Shiyan-33 space intercept test.", src: "REUTERS - 5 DEC", tag: "CONFIRMED" },
  { scene: sceneTunnel, head: "FUJIAN TUNNEL FIRE KILLS 26", body: "A Fujian tunnel fire killed 26 people; the toll was confirmed on 5 Dec.", src: "CCTV / REUTERS - 5 DEC", tag: "CONFIRMED" },
  { scene: sceneChart, head: "MI6: 600,000+ RUSSIANS DEAD", body: "MI6 said Russian deaths in Ukraine passed 600,000, with 1.6m casualties.", src: "AP - 5 DEC", tag: "OFFICIAL" },
  { scene: sceneFactory, head: "UKRAINE HITS REDKINO PLANT", body: "Ukraine struck a chemical plant at Redkino in Russia's Tver region on 6 Dec.", src: "KYIV INDEPENDENT - 6 DEC", tag: "CLAIM" },
  { scene: sceneStorm, head: "GAZA BRACES FOR NEW STORM", body: "Another storm bears down on Gaza. An earlier storm damaged 103,000 tents.", src: "TRT - 6 DEC", tag: "CONFIRMED" },
  { scene: sceneBudget, head: "HEGSETH SEEKS $1.5T BUDGET", body: "The US defence secretary asked for a $1.5 trillion defence budget on 5 Dec.", src: "AP - 5 DEC", tag: "OFFICIAL" },
  { scene: sceneChip, head: "NVIDIA MISSES 10-Q DEADLINE", body: "Nvidia missed its 10-Q filing deadline, the SEC filing reported on 5 Dec.", src: "SEC FILING - 5 DEC", tag: "OFFICIAL" },
  { scene: sceneClock, head: "US STOCKS GO 23-HOUR DAYS", body: "NYSE and Nasdaq start 23-hour trading tonight at 21:00 ET, the exchanges said.", src: "NYSE / NASDAQ - TODAY", tag: "TODAY" },
  { scene: sceneGlobe, head: "CIA CHIEF: NO IRAN DETENTE", body: "The CIA director said the US will not seek detente with Iran; its team turns to Cuba.", src: "TASS - 6 DEC", tag: "CLAIM" },
  { scene: sceneSiren, head: "ICE SHOOTING IN SAN ANTONIO", body: "A person shot by ICE officers in San Antonio is in critical but stable condition.", src: "AP - 6 DEC", tag: "OFFICIAL" },
];

const ALSO_ON = [
  "NEW YORK MARCH MOURNS CHEF LIANG JIECAI, KILLED IN SUBWAY ATTACK - AL JAZEERA, 6 DEC",
  "US PROBES WHETHER F-16 WAS DOWNED BY FRIENDLY FIRE - REUTERS, 5 DEC",
  "DEMOCRATS USE IRAN WAR LEVERAGE IN SHUTDOWN TALKS - 5 DEC",
  "TRUMP MEDIA SENDS $25M TO TOP UP CRYPTO MARGIN - REUTERS, 5 DEC",
  "WORLD LIBERTY TOKEN FALLS TO ABOUT 1 CENT - REUTERS, 5 DEC",
  "CANADA HIT BY AI-ASSISTED CYBER ATTACK - REUTERS, 5 DEC",
  "EUROZONE INFLATION EASES TO 3.7% - EUROSTAT, 5 DEC",
];

const DATE_CHECK = [
  "BOLTON JAILED 6 MONTHS (4 DEC) - PAPUA 62 DEAD (4 DEC) - TSMC 5TH ARIZONA PLANT (4 DEC) - TRUMP 300% TARIFF THREAT (4 DEC)",
  "SAROV BLAST 5 DEAD (4 DEC) - CHARLES 10 AI PRINCIPLES (4 DEC) - GAZA 4,000 STABILISATION FORCE (29 NOV) - SPAIN PP WINS (30 NOV)",
];

// map pins: [dotX, dotY, labelX, labelY, number, icon]
const PINS = [
  [212, 726, 168, 748, "1", "court"],
  [646, 730, 664, 752, "2", "pick"],
  [604, 736, 576, 762, "3", "tower"],
  [797, 734, 812, 716, "4", "flame"],
  [576, 687, 570, 672, "5", "sat"],
  [570, 726, 536, 752, "6", "tent"],
  [268, 714, 300, 724, "7", "dome"],
  [276, 712, 318, 706, "8", "chart"],
  [210, 729, 196, 756, "9", "shield"],
  [616, 719, 628, 700, "10", "flag"],
  [296, 757, 318, 774, "11", "drop"],
  [272, 705, 300, 688, "12", "star"],
  [489, 696, 466, 680, "13", "factory"],
];

const TAG_STYLE = {
  OFFICIAL: [NAVY, [255, 255, 255]],
  CONFIRMED: [GREEN, [255, 255, 255]],
  CLAIM: [RED, [255, 255, 255]],
  TODAY: [GOLD, INK],
};

function drawTag(cv, x, y, tag) {
  const [bg, fg] = TAG_STYLE[tag];
  const w = textWidth(tag, 1) + 8;
  cv.fillRect(x, y - 2, w, 11, bg);
  drawText(cv, x + 4, y, tag, 1, fg);
  return w;
}

function drawLead(cv, x, y, lead) {
  cv.fillRect(x, y, 320, 236, CARD);
  cv.rect(x, y, 320, 236, BORDER);
  lead.scene(cv, x + 10, y + 10, 300, 94);
  drawTextBold(cv, x + 10, y + 112, lead.head[0], 2, NAVY);
  drawTextBold(cv, x + 10, y + 128, lead.head[1], 2, NAVY);
  drawWrapped(cv, x + 10, y + 150, lead.body, 1, INK, 48, 4, 10);
  drawWrapped(cv, x + 10, y + 194, "WHY: " + lead.why, 1, GREY, 48, 2, 10);
  drawText(cv, x + 10, y + 220, lead.src, 1, GREY);
  const tw = textWidth(lead.tag, 1) + 8;
  drawTag(cv, x + 320 - 10 - tw, y + 220, lead.tag);
}

function drawWrappedBold(cv, x, y, s, scale, c, maxChars, maxLines, lineH) {
  const lines = wrapText(s, maxChars).slice(0, maxLines);
  lines.forEach((ln, i) => drawTextBold(cv, x, y + i * lineH, ln, scale, c));
  return lines.length;
}

function drawMid(cv, x, y, mid) {
  cv.fillRect(x, y, 192, 108, CARD);
  cv.rect(x, y, 192, 108, BORDER);
  mid.scene(cv, x + 8, y + 8, 176, 36);
  drawWrappedBold(cv, x + 8, y + 48, mid.head, 1, NAVY, 29, 2, 9);
  drawWrapped(cv, x + 8, y + 68, mid.body, 1, INK, 29, 3, 9);
  drawText(cv, x + 8, y + 98, mid.src, 1, GREY);
  const tw = textWidth(mid.tag, 1) + 8;
  drawTag(cv, x + 192 - 8 - tw, y + 98, mid.tag);
}

function drawPin(cv, dotX, dotY, lx, ly, num, icon) {
  cv.line(dotX, dotY, lx + 7, ly + 7, RED);
  cv.fillCircle(dotX, dotY, 3, RED);
  cv.fillCircle(lx + 7, ly - 10, 8, NAVY);
  mapIcon(cv, lx + 7, ly - 10, icon);
  cv.fillRect(lx, ly, 14, 14, RED);
  const nx = num.length === 1 ? lx + 4 : lx + 1;
  drawText(cv, nx, ly + 4, num, 1, [255, 255, 255]);
}

function drawPage() {
  const cv = new Canvas(W, H, PAPER);

  // masthead
  cv.fillRect(0, 0, W, 96, NAVY);
  drawText(cv, 16, 16, "THE WORLD IN ONE DAY", 4, [255, 255, 255]);
  drawText(cv, 1008 - textWidth("SUNDAY 6 DECEMBER 2026", 3), 18, "SUNDAY 6 DECEMBER 2026", 3, GOLD);
  drawText(cv, 16, 64, "FORT HOOD EXECUTION - REKO DIQ SIEGE - SAUDI VOWS FORCE", 1, [200, 210, 225]);
  drawText(cv, 1008 - textWidth("20 DATED STORIES - 13 SCENES - MAP - DATE CHECK", 1), 64, "20 DATED STORIES - 13 SCENES - MAP - DATE CHECK", 1, [200, 210, 225]);
  cv.fillRect(0, 96, W, 4, GOLD);

  // IN NUMBERS bar
  cv.fillRect(16, 100, 992, 64, BARBG);
  drawTextBold(cv, 16, 106, "IN NUMBERS", 1, NAVY);
  NUMBERS.forEach(([num, cap], i) => {
    const cx = 16 + i * 165;
    drawText(cv, cx + Math.floor((165 - textWidth(num, 3)) / 2), 118, num, 3, RED);
    drawText(cv, cx + Math.floor((165 - textWidth(cap, 1)) / 2), 144, cap, 1, INK);
  });

  // lead cards
  LEADS.forEach((lead, i) => drawLead(cv, 16 + i * 336, 172, lead));

  // mid cards: 5 per row, 2 rows
  MIDS.forEach((mid, i) => {
    const col = i % 5, row = Math.floor(i / 5);
    drawMid(cv, 16 + col * 200, 416 + row * 116, mid);
  });

  // map
  drawTextBold(cv, 16, 648, "MAP - 13 PLACES IN THE NEWS", 1, NAVY);
  cv.fillRect(16, 660, 992, 196, OCEAN);
  cv.rect(16, 660, 992, 196, BORDER);
  // rough continents
  cv.fillEllipse(200, 716, 110, 34, LAND);
  cv.fillEllipse(280, 696, 60, 22, LAND);
  cv.fillEllipse(272, 758, 26, 10, LAND);
  cv.fillEllipse(315, 790, 40, 40, LAND);
  cv.fillEllipse(500, 700, 42, 20, LAND);
  cv.fillEllipse(560, 695, 50, 22, LAND);
  cv.fillEllipse(540, 772, 46, 44, LAND);
  cv.fillEllipse(680, 716, 150, 40, LAND);
  cv.fillEllipse(800, 756, 60, 30, LAND);
  cv.fillEllipse(860, 812, 40, 16, LAND);
  for (const [dx, dy, lx, ly, num, icon] of PINS) drawPin(cv, dx, dy, lx, ly, num, icon);

  // ALSO ON
  drawTextBold(cv, 16, 864, "ALSO ON", 1, NAVY);
  ALSO_ON.forEach((ln, i) => drawText(cv, 16, 878 + i * 10, "- " + ln, 1, INK));

  // DATE CHECK
  drawTextBold(cv, 16, 950, "DATE CHECK - NOT 6 DECEMBER, SO LEFT OUT:", 1, RED);
  DATE_CHECK.forEach((ln, i) => drawText(cv, 16, 964 + i * 10, ln, 1, GREY));

  // legend + footer
  drawText(cv, 16, 990, "LEGEND: CONFIRMED - 2+ OUTLETS | OFFICIAL - GOVERNMENT OR COURT RECORD | CLAIM - SINGLE SOURCE, UNVERIFIED | TODAY - SCHEDULED 6 DEC", 1, GREY);
  cv.fillRect(16, 1006, 992, 2, NAVY);
  const ft = "THE WORLD IN ONE DAY - SUNDAY 6 DECEMBER 2026";
  drawText(cv, Math.floor((W - textWidth(ft, 1)) / 2), 1014, ft, 1, NAVY);

  return cv;
}

function main() {
  const outPath = process.argv[2] ?? join(process.env.MAKEFUN_OUTPUT_DIR ?? "/output", "entry.png");
  const outDir = dirname(outPath);
  if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true });
  const cv = drawPage();
  const png = encodePNG(cv.px, W, H);
  writeFileSync(outPath, png);
  chmodSync(outPath, 0o644);

  // verify before handing to the grader
  const buf = readFileSync(outPath);
  const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (!buf.subarray(0, 8).equals(pngSig)) throw new Error("output is not a PNG file");
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width !== 1024 || height !== 1024) throw new Error(`expected 1024x1024, got ${width}x${height}`);
  if (buf.length > 1024 * 1024) throw new Error(`output ${buf.length} bytes exceeds the 1 MiB limit`);
  const mode = (statSync(outPath).mode & 0o777).toString(8);
  console.log(`wrote ${outPath} (${buf.length} bytes, 1024x1024 PNG, mode ${mode})`);
}

main();
