import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
const srcRenderer = path.join(root, "src", "renderer");
const dstRenderer = path.join(root, "dist", "renderer");
fs.mkdirSync(dstRenderer, { recursive: true });

for (const file of ["index.html", "styles.css"]) {
  fs.copyFileSync(path.join(srcRenderer, file), path.join(dstRenderer, file));
}
console.log("[build] Copied renderer HTML/CSS assets to dist/renderer");
