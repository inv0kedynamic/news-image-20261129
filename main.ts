// The World in One Picture — entry program for make.fun's "Sum up 29 November's world news in
// one image" bounty (Node 22, standard library only).
//
// The entry is a single image, entry.png beside this file: a newspaper front page summing up the
// world news of Sunday 29 November 2026, drawn by render_poster.py from that day's wire reports.
// This program copies it to the output directory as entry.png, then checks the copy against the
// gate's limits — a whole PNG or JPEG, at most 1 MiB, at most 1024 by 1024 pixels — and names
// any limit it is past on stderr, so a local run shows a problem before the entry is submitted.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

/** Every way the picture breaks a gate limit: its byte size, its pixel size, or its wholeness. */
function pictureProblems(b: Buffer, limits: { maxBytes: number; maxWidth: number; maxHeight: number }): string[] {
  const problems: string[] = [];
  if (b.length > limits.maxBytes) problems.push(`${b.length} bytes, over the ${limits.maxBytes}-byte cap`);
  const size = pngSize(b) ?? jpegSize(b);
  if (size === null) {
    problems.push('neither a PNG nor a JPEG by its first bytes');
    return problems;
  }
  if (size.width > limits.maxWidth || size.height > limits.maxHeight) {
    problems.push(`${size.width}x${size.height} pixels, over the ${limits.maxWidth}x${limits.maxHeight} cap`);
  }
  const broken = isPng(b) ? pngBroken(b) : jpegBroken(b);
  if (broken !== null) problems.push(broken);
  return problems;
}

function isPng(b: Buffer): boolean {
  return b.length >= 8 && [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a].every((v, i) => b[i] === v);
}

/** A PNG's pixel size from its IHDR, or null when the file is not a PNG with one. */
function pngSize(b: Buffer): { width: number; height: number } | null {
  if (!isPng(b) || b.length < 24 || b.toString('latin1', 12, 16) !== 'IHDR') return null;
  return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
}

/** A JPEG's pixel size from its first frame header, or null when no frame header is found. */
function jpegSize(b: Buffer): { width: number; height: number } | null {
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const marker = b[at + 1]!;
    if (marker === 0xff) at += 1;
    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;
    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: b.readUInt16BE(at + 7), height: b.readUInt16BE(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) return null;
    else at += 2 + b.readUInt16BE(at + 2);
  }
  return null;
}

/** CRC-32 (PNG's polynomial) of a byte range, table-driven. */
const CRC_TABLE = (() => {
  const table = new Int32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c;
  }
  return table;
})();

function crc32(b: Buffer, from: number, to: number): number {
  let c = 0xffffffff;
  for (let i = from; i < to; i++) c = CRC_TABLE[(c ^ b[i]!) & 0xff]! ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

/**
 * What makes a PNG not whole — a chunk running past the file, a bad chunk checksum, no IEND —
 * or null when its chunks tile the file exactly and every checksum holds.
 */
function pngBroken(b: Buffer): string | null {
  let at = 8;
  let sawIend = false;
  while (at < b.length) {
    if (at + 12 > b.length) return 'a chunk header runs past the end of the file';
    const length = b.readUInt32BE(at);
    const type = b.toString('latin1', at + 4, at + 8);
    if (at + 12 + length > b.length) return `chunk ${type} runs past the end of the file`;
    if (crc32(b, at + 4, at + 8 + length) !== b.readUInt32BE(at + 8 + length)) return `chunk ${type} has a bad checksum`;
    if (type === 'IEND') sawIend = true;
    at += 12 + length;
  }
  if (at !== b.length) return 'trailing bytes after the last chunk';
  return sawIend ? null : 'no IEND chunk';
}

/** What makes a JPEG not whole — it does not end at its end-of-image marker — or null. */
function jpegBroken(b: Buffer): string | null {
  return b.length >= 2 && b[b.length - 2] === 0xff && b[b.length - 1] === 0xd9
    ? null
    : 'does not end with the JPEG end-of-image marker';
}

// ---- the run itself, after every helper above is initialised ----

const source = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(source, join(outDir, 'entry.png'));

const bytes = readFileSync(source);
for (const problem of pictureProblems(bytes, { maxBytes: 1_048_576, maxWidth: 1024, maxHeight: 1024 })) {
  console.error(`entry.png: ${problem}`);
}
