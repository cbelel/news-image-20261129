import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

// Original vector-style artwork is rasterized at build time with real fonts.
// The checked-in PNG keeps runtime fully offline and dependency-free.
const root = dirname(fileURLToPath(import.meta.url));
const destination = resolve(process.env.MAKEFUN_OUTPUT_DIR || '/output');
const image = readFileSync(join(root, 'entry.png'));
if (image.readUInt32BE(16) !== 1024 || image.readUInt32BE(20) !== 1024) {
  throw new Error('Artwork must be 1024 by 1024 pixels');
}
if (image.length > 1024 * 1024) throw new Error('Artwork is over 1 MiB');
mkdirSync(destination, { recursive: true });
writeFileSync(join(destination, 'entry.png'), image);
console.log(createHash('sha256').update(image).digest('hex'));
