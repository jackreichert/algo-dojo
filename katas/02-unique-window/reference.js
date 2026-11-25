export function longestUniqueSpan(log) {
  const last = new Map();
  let start = 0;
  let best = 0;
  for (let index = 0; index < log.length; index += 1) {
    const char = log[index];
    const previous = last.has(char) ? last.get(char) : null;
    if (previous !== null && previous >= start) {
      start = previous + 1;
    }
    last.set(char, index);
    best = Math.max(best, index - start + 1);
  }
  return best;
}
