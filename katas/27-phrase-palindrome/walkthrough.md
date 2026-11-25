# Walkthrough: Phrase palindrome

Open this when you have a solution, or when you want the lesson.

## What they are asking

Do the letters and digits read the same forward and backward, ignoring case?

## Slow version

Copy the letters and digits into a new string, lowercased, and compare it to its reverse. That is correct and uses linear extra memory.

## Insight

Keep an index at each end. Skip characters that are not letters or digits. Compare the two ends in lower case. A mismatch fails. Meeting in the middle succeeds.

## Walk `race a car`

The ends `r` and `r` match, then `a` and `a`, then `c` and `c`. The next pair is `e` and `a`. They differ, so the phrase is not a palindrome.

`A man, a plan, a canal: Panama` matches all the way in. The spaces, the comma, and the colon are skipped. Case is folded.

An empty string never enters the loop, so it is a palindrome. `.,` has nothing to compare, so it is a palindrome too. `0P` compares `0` with `p` and fails.

## Solution

```python
def phrase_palindrome(text: str) -> bool:
    lo, hi = 0, len(text) - 1
    while lo < hi:
        while lo < hi and not text[lo].isalnum():
            lo += 1
        while lo < hi and not text[hi].isalnum():
            hi -= 1
        if text[lo].lower() != text[hi].lower():
            return False
        lo += 1
        hi -= 1
    return True
```

This is the same code as `reference.py`.

## Cost

- Time: O(n).
- Memory: O(1).

## Pitfalls

- Building a cleaned string when the bound asks for constant extra memory.
- Skipping only spaces. Punctuation has to move too. `isalnum` is the test.
- Comparing without folding case. `A` and `a` are the same letter here.
- Moving an end past the other end. Stop skipping when the indexes meet.

## Follow-ups

- The longest palindromic slice. Expand around a center. That is a different window.
- Allow one deletion. When the ends differ, try skipping either end once.
- A stream of characters, and you may answer early when a mismatch is certain.

## Close the interview

"Two indexes. I skip anything that is not a letter or a digit, compare the ends in lower case, and accept when the indexes meet."
