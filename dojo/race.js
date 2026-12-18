import { readFileSync } from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

export async function timeCases(spec) {
  const solution = await import(fileHref(spec.kataDir, "solution.js"));
  const reference = await import(fileHref(spec.kataDir, "reference.js"));
  const sheet = solution[spec.exportName];
  const original = reference[spec.exportName];
  if (typeof sheet !== "function" || typeof original !== "function") {
    return { error: `Your sheet has no ${spec.exportName}.`, code: 1 };
  }
  const first = spec.cases[0];
  const probed = probe(sheet, original, first, spec.maxMs);
  if (probed !== null) {
    return probed;
  }
  const rows = [];
  for (const item of spec.cases) {
    rows.push({
      n: item.n,
      sheetMs: timeCall(sheet, item.args, spec.minMs, spec.maxMs),
      referenceMs: timeCall(original, item.args, spec.minMs, spec.maxMs),
    });
  }
  return { rows };
}

function probe(sheet, reference, item, maxMs) {
  const sheetCall = once(sheet, item.args, maxMs);
  const refCall = once(reference, item.args, maxMs);
  if (sheetCall.error && refCall.error) {
    return { error: "This input is not valid for a race, so this kata has no scale yet.", code: 2 };
  }
  if (sheetCall.error) {
    return {
      error: `Your sheet raised ${sheetCall.error.name}: ${sheetCall.error.message} at n=${item.n}.`,
      code: 1,
    };
  }
  if (refCall.error) {
    return {
      error: `The reference raised ${refCall.error.name}: ${refCall.error.message}. This kata has no scale yet.`,
      code: 2,
    };
  }
  if (!sameJson(sheetCall.result, refCall.result)) {
    return {
      error: `The results differ at n=${item.n}, so the times would not be fair.\nYour sheet: ${clip(sheetCall.result)}\nReference: ${clip(refCall.result)}`,
      code: 1,
    };
  }
  return null;
}

function once(fn, args, maxMs) {
  const started = performance.now();
  try {
    const result = fn(...structuredClone(args));
    if (performance.now() - started > maxMs) {
      return { error: null, result, capped: true };
    }
    return { error: null, result, capped: false };
  } catch (error) {
    return { error, result: undefined, capped: false };
  }
}

function timeCall(fn, args, minMs, maxMs) {
  const started = performance.now();
  let laps = 0;
  while (true) {
    const lapStart = performance.now();
    try {
      fn(...structuredClone(args));
    } catch {
      return null;
    }
    laps += 1;
    const elapsed = performance.now() - started;
    if (performance.now() - lapStart > maxMs || elapsed >= minMs || elapsed >= maxMs) {
      return elapsed / laps;
    }
  }
}

function sameJson(left, right) {
  try {
    return JSON.stringify(left) === JSON.stringify(right);
  } catch {
    return false;
  }
}

function clip(value) {
  let text;
  try {
    text = JSON.stringify(value);
  } catch {
    text = String(value);
  }
  if (text === undefined) {
    return "undefined";
  }
  return text.length > 120 ? `${text.slice(0, 117)}...` : text;
}

function fileHref(kataDir, filename) {
  return pathToFileURL(path.join(kataDir, filename)).href;
}

const isMain = process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href;
if (isMain) {
  const spec = JSON.parse(readFileSync(0, "utf8"));
  const result = await timeCases(spec);
  process.stdout.write(JSON.stringify(result));
}
