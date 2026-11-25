# Hints

## 1

Comparison is optional when the values are integers in a small span.

## 2

Count each value, shifted so the minimum lands at index 0. Turn the counts into a prefix.

## 3

Walk the input from the right. The prefix says the slot. Decrement it after you place the value.
