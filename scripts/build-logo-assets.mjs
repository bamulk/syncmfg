// Rebuilds the logo PNGs in public/ from the vector sources in public/.
//
//   node scripts/build-logo-assets.mjs
//
// Sources (the client's SYNC_Logo_Final.svg, supplied 2026-11-24):
//   sync-logo.svg        full logo, as supplied
//   sync-logo-white.svg  same paths, all white (navy footer)
//   sync-mark.svg        the hexagon mark alone, square viewBox
//
// Outputs:
//   sync-logo.png        800 wide, transparent (schema.org Organization logo)
//   sync-logo-white.png  800 wide, transparent
//   sync-mark.png        256x256, transparent (PNG favicon fallback)
//   sync-mark-apple.png  180x180 on white (apple-touch-icon; iOS turns
//                        transparency black), mark at about 80% of the canvas
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

// sharp's ESM entry uses import attributes, which Node 20.9 can't parse;
// its CommonJS entry works on every supported Node.
const sharp = createRequire(import.meta.url)("sharp");

const pub = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "public");
const p = (name) => path.join(pub, name);

// Render SVGs at a high density so resizing down stays crisp.
const DENSITY = 300;

async function logoPng(svg, png, width) {
  const info = await sharp(p(svg), { density: DENSITY })
    .resize({ width })
    .png({ compressionLevel: 9 })
    .toFile(p(png));
  console.log(`${png}: ${info.width}x${info.height}`);
}

await logoPng("sync-logo.svg", "sync-logo.png", 800);
await logoPng("sync-logo-white.svg", "sync-logo-white.png", 800);

{
  const info = await sharp(p("sync-mark.svg"), { density: DENSITY })
    .resize(256, 256, { fit: "contain", background: { r: 0, g: 0, b: 0, alpha: 0 } })
    .png({ compressionLevel: 9 })
    .toFile(p("sync-mark.png"));
  console.log(`sync-mark.png: ${info.width}x${info.height}`);
}

{
  const size = 180;
  // sync-mark.svg already has ~4% padding; scale so the canvas around it
  // brings the mark itself to about 80% of 180.
  const inner = Math.round((size * 0.8) * 1.08);
  const mark = await sharp(p("sync-mark.svg"), { density: DENSITY })
    .resize(inner, inner, { fit: "contain", background: { r: 0, g: 0, b: 0, alpha: 0 } })
    .png()
    .toBuffer();
  const info = await sharp({
    create: { width: size, height: size, channels: 4, background: "#ffffff" },
  })
    .composite([{ input: mark, gravity: "center" }])
    .flatten({ background: "#ffffff" })
    .png({ compressionLevel: 9 })
    .toFile(p("sync-mark-apple.png"));
  console.log(`sync-mark-apple.png: ${info.width}x${info.height}`);
}
