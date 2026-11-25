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
