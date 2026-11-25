import path from "node:path";
import { pathToFileURL } from "node:url";

export async function loadKata(kataDir) {
  const filename = process.env.DOJO_REFERENCE === "1" ? "reference.js" : "solution.js";
  const href = pathToFileURL(path.join(kataDir, filename)).href;
  return import(href);
}
