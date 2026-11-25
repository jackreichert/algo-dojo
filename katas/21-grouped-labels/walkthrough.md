# Walkthrough: Grouped labels

Open this when you have a solution, or when you want the lesson.

## What they are asking

Cluster words that are anagrams of each other. Preserve input order inside a cluster, and order the clusters by first appearance.

## Slow version

Compare every pair. Sorting each word to compare is fine. The pair scan is O(n²) word comparisons. A map removes that.

## Insight

Two words are anagrams when their sorted characters match. Use that sorted tuple as a dictionary key.

Append each word to the list for its key. Remember the keys in the order you first see them, so the groups come out in appearance order. A plain dict in Python 3.7+ already keeps insertion order. An explicit key list says the same thing if you do not want to rely on that.

Case matters. `Ab` and `ab` are different keys.

## Walk `eat, tea, tan, ate, nat, bat`

- `aet` starts a group: eat, then tea, then ate.
- `ant` starts the next group: tan, then nat.
- `abt` starts the last group: bat.

## Solution

```python
from collections import defaultdict


def grouped_labels(words: list[str]) -> list[list[str]]:
    groups: dict[tuple[str, ...], list[str]] = defaultdict(list)
    order: list[tuple[str, ...]] = []
    for word in words:
        key = tuple(sorted(word))
        if key not in groups:
            order.append(key)
        groups[key].append(word)
    return [groups[key] for key in order]
```

This is the same code as `reference.py`.

## Cost

- Time: O(n * k log k), where k is the length of a word. Sorting each word dominates.
- Memory: O(n * k) for the groups and the keys.

If every word is lowercase English, a 26-count tuple is a key you can build in O(k). The sort disappears. This prompt allows any character, so the sorted word stays honest.

## Pitfalls

- Using a set of characters as the key. `aa` and `a` collapse.
- Sorting the groups alphabetically when the prompt asked for appearance order.
- Lowercasing without being asked. `Ab` and `ab` are different families here.

## Follow-ups

- Find whether any anagram of a word is in a dictionary. Store the sorted keys of the dictionary.
- Group shifts, where `abc` and `bcd` match because each letter moved by the same amount. The key is the gap between adjacent letters, not the sorted word.
- Stream the words. Emit a group only when asked. The same map works.

## Close the interview

"An anagram is a multiset of characters. I use the sorted characters as the map key, append words in input order, and emit groups in the order their key first appeared."
