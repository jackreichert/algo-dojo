import path from "node:path";
import { pathToFileURL } from "node:url";

import { pairExports } from "./compare.js";

export async function loadKata(kataDir) {
  if (process.env.DOJO_REFERENCE === "1") {
    return import(fileHref(kataDir, "reference.js"));
  }
  const solution = await import(fileHref(kataDir, "solution.js"));
  if (process.env.DOJO_SUBMIT !== "1") {
    return solution;
  }
  const reference = await import(fileHref(kataDir, "reference.js"));
  return pairExports(solution, reference);
}

function fileHref(kataDir, filename) {
  return pathToFileURL(path.join(kataDir, filename)).href;
}
