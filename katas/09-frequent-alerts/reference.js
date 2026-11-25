export function frequentAlerts(alerts, k) {
  if (k < 0) {
    throw new Error("k must be >= 0");
  }
  if (k === 0 || alerts.length === 0) {
    return [];
  }
  const counts = new Map();
  for (const name of alerts) {
    counts.set(name, (counts.get(name) ?? 0) + 1);
  }
  const ranked = [...counts.entries()].sort((left, right) => {
    if (left[1] !== right[1]) {
      return right[1] - left[1];
    }
    if (left[0] < right[0]) {
      return -1;
    }
    if (left[0] > right[0]) {
      return 1;
    }
    return 0;
  });
  return ranked.slice(0, k).map(([name]) => name);
}
