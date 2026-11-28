# Walkthrough: Fewest coins

Open this when you have a solution, or when you want the lesson.

## 1. The problem and the gotchas

What they asked, and the mistakes that lose the interview.

### What they are asking

The fewest coins that sum to an amount, with unlimited use of each denomination. Impossible amounts have no answer.

### Gotchas

- Taking the largest coin first and stopping. Name a counterexample before you code.
- Looping the amount outside and the coins inside, downward. You then allow each coin once.
- Using 0 as the sentinel for impossible. Zero already means "no coins needed."
- Forgetting `amount == 0`.

## 2. The solutions

The slow version, the better idea, one example, and the cost.

### Slow version

Try every count. Recursion with a cache also works: the answer for `amount` is one plus the best answer among `amount - coin`. Without the cache that tree is exponential. Greedy, taking the largest coin that fits, is a third idea, and it is wrong for this coin set.

### Insight

Let `best[value]` be the fewest coins that make `value`.

`best[0]` is 0. Every other cell starts as impossible.

For each coin, and for every value that coin can reach, you may add one coin to a way of making `value - coin`:

`best[value] = min(best[value], best[value - coin] + 1)`

Walk values upward so a coin can be used more than once. If you walked downward, each coin would be used at most once. That is a different problem.

If the final cell is still impossible, return `None`.

### Walk amount 11 with coins 1, 5, 6

After the 1s, every amount costs that many pennies. The 5s and 6s then improve the later cells. `best[11]` becomes 2, from `best[5] + 1` or `best[6] + 1`.

Greedy takes 6 and then five 1s. That is six coins. The table finds two.

### Cost

- Time: O(amount * denominations).
- Memory: O(amount).

## 3. The code

Write this version on the sheet.

### Best solution

```python
def fewest_coins(amount: int, coins: list[int]) -> int | None:
    if amount < 0 or any(coin < 1 for coin in coins):
        raise ValueError("amount and coins must be non-negative, coins at least 1")
    denominations = sorted(set(coins))
    impossible = amount + 1
    best = [0] + [impossible] * amount
    for coin in denominations:
        for value in range(coin, amount + 1):
            best[value] = min(best[value], best[value - coin] + 1)
    if best[amount] > amount:
        return None
    return best[amount]
```

This is the same code as `reference.py`.

## Follow-ups

- How many combinations make the amount, order ignored? Same table, but add ways instead of taking a min. Kata-shaped: one dimension, coins in the outer loop.
- How many permutations, order matters? Put the amount loop outside.
- Return the coins, not the count. Store the previous coin next to `best[value]` and walk backward.

## Close the interview

"Greedy fails, so I fill a table. `best[value]` is the fewest coins that make that value. Each coin updates every larger value from the ways I already know. Unlimited coins means I walk the values upward."

## Write the sheet

The tests already say what the function must do. The sheet should read as the sentence you say. The craft lesson is [Write the sheet](../../lessons/write-the-sheet.md). It follows [Mithril's tutor](https://github.com/jackreichert/mithril/blob/main/skills/tutor.md) and the [readable-code theme](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/03-Readable-Code.md).
