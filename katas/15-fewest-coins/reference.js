export function fewestCoins(amount, coins) {
  if (amount < 0 || coins.some((coin) => coin < 1)) {
    throw new Error("amount and coins must be non-negative, coins at least 1");
  }
  const denominations = [...new Set(coins)].sort((a, b) => a - b);
  const impossible = amount + 1;
  const best = [0];
  for (let index = 0; index < amount; index++) {
    best.push(impossible);
  }
  for (const coin of denominations) {
    for (let value = coin; value <= amount; value++) {
      best[value] = Math.min(best[value], best[value - coin] + 1);
    }
  }
  if (best[amount] > amount) {
    return null;
  }
  return best[amount];
}
