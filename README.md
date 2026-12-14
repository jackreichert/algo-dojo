# Algo Dojo

Coding katas for a job search. Each kata has a prompt, a blank worksheet, tests, and a walkthrough you open when you want the lesson. The worksheet is `solution.py` or `solution.js`.

The set follows the category map on [AlgoExpert](https://www.algoexpert.io/questions) and the pattern groups in the [Blind 75](https://neetcode.io/practice/practice/blind75). Prompts and tests here are original. The algorithms are the standard ones those lists use. Nothing in this repo is copied from those sites.

The practice method is the one in [AlgoExpert and Technical Interviews](https://jackreichert.com/2023/06/23/algoexpert-and-technical-interviews/): about half an hour, walk the prompt, compare a slow solution and a better one by time and memory, then code. If you get stuck, take one hint. If you are still stuck, read the walkthrough, close it, and solve the worksheet again. That essay's working number was about 25 problems before the patterns started to show up in real interviews, and about 50 before they felt comfortable. Katas 01–25 are that first pass. Katas 26–33 are the next patterns. Katas 43–48 are the structures you build by hand. Fluency comes from the drill, timed or not, and from solving a kata again on a blank sheet.

## How to work

Work in this directory. Run `uv sync` once. Then:

```bash
uv run dojo next
uv run dojo show 01
```

`show` prints when you last solved it, then the prompt. The same text is `katas/01-pair-sum/prompt.md`. A kata you have not solved prints `Last solved: never`.

Write your code in `katas/01-pair-sum/solution.py`. Save that file. Run:

```bash
uv run dojo test 01
```

The same kata in JavaScript is `solution.js`:

```bash
uv run dojo test 01 --lang js
```

The tests call the function in the prompt. A passing run marks that language solved on this machine. Python and JavaScript are tracked separately. The mark lives in `.dojo/`, which git ignores.

Say the slow version, its cost, and a better version before you type. Those moves are [The drill](lessons/the-drill.md). The names come from [Mithril](https://github.com/jackreichert/mithril). When the tests pass, the command prints follow-up questions. Answer them out loud. Then read `walkthrough.md`. The lesson has three parts: the problem and the gotchas, the other solutions, and the code. Every walkthrough ends with a pointer to [Write the sheet](lessons/write-the-sheet.md), a short lesson on names, depth, and comments. Then:

```bash
uv run dojo next
```

### Which file

| File | What you do with it |
|---|---|
| `prompt.md` | Read the question. |
| `solution.py` | Python sheet. The tests load it. |
| `stub.py` | Leave it. It stays blank. `dojo redo` copies it over `solution.py`. |
| `solution.js` | JavaScript sheet. `dojo test 01 --lang js` loads it. |
| `stub.js` | Leave it. `dojo redo 01 --lang js` copies it over `solution.js`. |
| `hints.md` | Leave it closed. `dojo hint 01` prints one nudge. |
| `test_kata.py` | Leave it. These are the Python checks. |
| `test_kata.js` | Leave it. These are the JavaScript checks. |
| `walkthrough.md` | Open after you have a solution, or when you want the lesson. Part 1 is the problem and the gotchas. Part 2 walks the solutions. Part 3 is the code. The lesson code is Python. |
| `lessons/write-the-sheet.md` | How the sheet should read: names, depth, and comments. Open it with any walkthrough. |
| `interview.md` | Sort katas only. Say it while you write the sheet. Open it with the lesson. |
| `reference.py` | Leave it closed. It is the walkthrough as code. `dojo check` loads it. |
| `reference.js` | Leave it closed. `dojo check --lang js` loads it. |

A print in `stub.py` does not run. The tests never import that file.

### Prints

`dojo test` runs pytest, and pytest holds stdout. A `print` inside your function shows up in the failure report when a test fails. A passing test stays quiet. Put the print on a path the test calls, and save `solution.py` before you run the test.

### When you are stuck

```bash
uv run dojo hint 01
uv run dojo hint 01 --all
```

Each hint is one nudge. The walkthrough stays closed. If you still want the lesson, read `walkthrough.md`, close it, and solve the kata again:

```bash
uv run dojo redo 01
```

`redo` archives the current `solution.py` under `.dojo/attempts/` when it differs from the stub, adds a line to `.dojo/attempts.jsonl`, then restores the blank sheet and closes the hints. `dojo list` shows `again` after a passing sheet is archived. `dojo attempts 01` lists those sheets.

## Get sharp

```bash
uv run dojo drill
uv run dojo drill --untimed
uv run dojo drill --pair
uv run dojo drill --pair --untimed
uv run dojo grade
uv run dojo hint 04
uv run dojo hint 04 --all
uv run dojo redo 04
uv run dojo patterns
uv run dojo next --pattern "dynamic programming"
```

`drill` starts a round and prints a four-step talk track. One kata uses that kata's minute budget. `--pair` takes the next two open katas and caps a timed round at 45 minutes. `--untimed` keeps the same round and drops the clock and the budget. `grade` runs the tests. A timed round also reports the clock. An untimed round does not.

`hint` reveals one of three nudges. The walkthrough stays closed. `--all` opens the three nudges. `redo` archives `solution.py` under `.dojo/attempts/` when it differs from the stub, adds a line to `.dojo/attempts.jsonl`, then copies `stub.py` back and closes the hints. A passing sheet counts as one solve. `dojo list` shows `again` while that sheet is blank.

When one kata passes, the command prints the follow-up questions. Answer them out loud. Then open the lesson.

## Catalog

| Id | Kata | Pattern | Level | Minutes |
|---|---|---|---|---|
| 01 | Pair sum | hash map | easy | 15 |
| 02 | Unique window | sliding window | medium | 25 |
| 03 | Merge blocks | intervals | medium | 20 |
| 04 | Warmer span | monotonic stack | medium | 25 |
| 05 | Rotated search | binary search | medium | 25 |
| 06 | Common lead | binary tree | medium | 25 |
| 07 | Open wings | grid graph | medium | 25 |
| 08 | Rollout order | topological sort | medium | 30 |
| 09 | Frequent alerts | heap / top-k | medium | 25 |
| 10 | Recent cache | design / LRU | medium | 35 |
| 11 | Relay cycle | linked list | easy | 20 |
| 12 | Minimum rooms | sweep / heap | medium | 25 |
| 13 | Subsequence | two pointers | easy | 15 |
| 14 | Squared sorted | two pointers | easy | 15 |
| 15 | Fewest coins | dynamic programming | medium | 30 |
| 16 | Quiet sum | dynamic programming | medium | 25 |
| 17 | Best stretch | dynamic programming | medium | 20 |
| 18 | Bracket match | stack | easy | 15 |
| 19 | Reverse relay | linked list | easy | 20 |
| 20 | Closest value | binary search tree | easy | 20 |
| 21 | Grouped labels | hash map | medium | 25 |
| 22 | Plain search | binary search | easy | 15 |
| 23 | Products aside | arrays | medium | 25 |
| 24 | Unmakeable change | greedy | easy | 20 |
| 25 | First unique | hash map | easy | 15 |
| 26 | Three sum | two pointers | medium | 30 |
| 27 | Phrase palindrome | two pointers | easy | 15 |
| 28 | Merge relays | linked list | easy | 20 |
| 29 | Minimum stack | design / stack | medium | 25 |
| 30 | Power set | backtracking | medium | 30 |
| 31 | Grid distance | graph bfs | medium | 25 |
| 32 | Prefix tree | trie | medium | 30 |
| 33 | Kth largest | heap / top-k | medium | 20 |
| 34 | Bubble sort | sorting | easy | 15 |
| 35 | Selection sort | sorting | easy | 15 |
| 36 | Insertion sort | sorting | easy | 20 |
| 37 | Merge sort | sorting | medium | 30 |
| 38 | Quick sort | sorting | medium | 30 |
| 39 | Heap sort | sorting | medium | 30 |
| 40 | Counting sort | sorting | medium | 25 |
| 41 | Radix sort | sorting | medium | 30 |
| 42 | Bucket sort | sorting | medium | 25 |
| 43 | Minimum heap | design / heap | medium | 30 |
| 44 | Chain map | design / hash table | medium | 35 |
| 45 | Search tree | design / search tree | medium | 35 |
| 46 | Ring queue | design / queue | easy | 25 |
| 47 | Union find | design / union find | medium | 25 |
| 48 | Doubly list | design / linked list | medium | 30 |
| 49 | Row bands | tree bfs | easy | 20 |
| 50 | Ordered tree | binary search tree | medium | 25 |
| 51 | Leaf totals | binary tree | easy | 20 |
| 52 | Orderings | backtracking | medium | 30 |
| 53 | Extra road | graphs / union find | medium | 25 |
| 54 | Ferry load | search / answer | medium | 30 |
| 55 | Common thread | dynamic programming | medium | 30 |
| 56 | Cheapest route | graph dijkstra | medium | 35 |
| 57 | Guided route | graph a-star | hard | 40 |

Kata 11 is the short one. The walkthrough also covers the usual follow-up: where the cycle starts. Katas 13–25 fill the categories the first pass skipped. Katas 26–33 add the triplet scan, a phrase palindrome, a list merge, a minimum stack, subsets, a shortest grid walk, a prefix tree, and a size-k heap.

Katas 34–42 are the sorts you write by hand. Comparison sorts are bubble, selection, insertion, merge, quick, and heap. The other three count or bucket the values: counting, radix, and bucket. Python's `sorted` is Timsort. These worksheets do not accept a call to it. Each of those folders has `interview.md`, the lines to say while you write the sort. Start them with `uv run dojo next --pattern sorting`.

Katas 43–48 are the structures you build by hand: a minimum heap, a hash map, a binary search tree, a ring queue, union-find, and a doubly linked list. Earlier katas call these structures. These worksheets ask you to write them. A prefix tree is kata 32, a minimum stack is kata 29, and an LRU cache is kata 10. Start the new set with `uv run dojo next --pattern design`.

Katas 49–57 are the next algorithms. Three trees: rows, a search-tree check, and root-to-leaf totals. Then every ordering of a list, the extra road in a web of towns, the smallest ferry that finishes on time, the longest shared subsequence, the cheapest toll, and a grid walk that estimates the remaining distance. Each of those lessons codes the best version and a lesser one an interview still asks to see. Start them with `uv run dojo show 49`.

Say the slow version, then the cost, then the better version, before you write code. `uv run dojo drill --pair` is the 45-minute shape.

## System design

System design is a second catalog. It is not part of `dojo next` or `dojo test`.

The map is [designs/README.md](designs/README.md). It follows the question list on [SystemsExpert](https://www.algoexpert.io/systems/questions). The prompts and the answers are original. Each prompt is one vague line. You ask the clarifying questions, then you design.

Each folder has `question.md` and `answers.md`. The answers file locks the clarifying questions, then gives a basic design, an advanced one, and the principles that design uses. The lessons for those names are [designs/principles.md](designs/principles.md). They come from [Mithril](https://github.com/jackreichert/mithril): queues, locks, load spreading, and the failure patterns around them. v1 is those thirteen questions.

## Commands

```bash
uv run dojo list          # catalog and which katas you have solved here
uv run dojo next          # first kata not marked solved
uv run dojo show 04       # last solved, then the prompt
uv run dojo attempts      # every archived sheet
uv run dojo attempts 04   # one kata, oldest first
uv run dojo attempts 04 2 # print the second archived sheet
uv run dojo test 04       # pytest against your solution.py
uv run dojo test 04 --lang js   # node tests against your solution.js
uv run dojo test          # every Python worksheet, including the ones you have not started
uv run dojo check         # prove the Python reference solutions still pass
uv run dojo check --lang js     # prove the JavaScript reference solutions still pass
uv run dojo drill         # start a timed round
uv run dojo drill --untimed
uv run dojo grade         # test that round
uv run pytest             # layout checks only; stubs stay blank
```

## Layout

```text
katas/04-warmer-span/
  prompt.md         # the question
  solution.py       # Python sheet
  stub.py           # the blank Python sheet, used by `dojo redo`
  solution.js       # JavaScript sheet
  stub.js           # the blank JavaScript sheet, used by `dojo redo --lang js`
  hints.md          # three nudges, opened by `dojo hint`
  test_kata.py      # Python checks
  test_kata.js      # JavaScript checks
  walkthrough.md    # lesson, after you solve
  reference.py      # Python solution, used by `dojo check`
  reference.js      # JavaScript solution, used by `dojo check --lang js`
  meta.json
```

`lessons/write-the-sheet.md` sits beside `katas/`. It is the craft lesson on names, depth, and comments. Every walkthrough links to it.

Tests load `solution.py`, or `solution.js` when you pass `--lang js`. `uv run dojo check` sets `DOJO_REFERENCE=1` and loads the reference file instead. See [How to work](#how-to-work) for the edit loop.

## Requirements

Python 3.11 or newer. This repo pins 3.13 in `.python-version`. `uv sync` installs pytest and the `dojo` command. JavaScript worksheets need Node 20 or newer. Node's built-in test runner runs them. There are no JavaScript dependencies to install.
