import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { loadKata } from "../../dojo/load_kata.js";

const kataDir = path.dirname(fileURLToPath(import.meta.url));
const kata = await loadKata(kataDir);
const { longestUniqueSpan } = kata;

void readFileSync;

test("test_examples", () => {
  assert.equal(longestUniqueSpan("abcabcbb"), 3);
  assert.equal(longestUniqueSpan("bbbb"), 1);
  assert.equal(longestUniqueSpan("pwwkew"), 3);
  assert.equal(longestUniqueSpan(""), 0);
  assert.equal(longestUniqueSpan("abba"), 2);
});

test("test_edges", () => {
  assert.equal(longestUniqueSpan("a"), 1);
  assert.equal(longestUniqueSpan("abcdef"), 6);
  assert.equal(longestUniqueSpan("dvdf"), 3);
  assert.equal(longestUniqueSpan("a b a"), 3);
  assert.equal(longestUniqueSpan("Aa"), 2);
});

test("test_repeat_behind_the_window_does_not_shrink_it", () => {
  // The first "a" is already outside the window when the third "a" arrives.
  assert.equal(longestUniqueSpan("abca"), 3);
  assert.equal(longestUniqueSpan("tmmzuxt"), 5);
});
