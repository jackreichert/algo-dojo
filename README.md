# Algo Dojo

Coding katas for a job search. Each kata has a prompt, a blank worksheet, tests, and a walkthrough you open when you want the lesson. The worksheet is `solution.py` or `solution.js`.

The set follows the category map on [AlgoExpert](https://www.algoexpert.io/questions) and the pattern groups in the [Blind 75](https://neetcode.io/practice/practice/blind75). Prompts and tests here are original. The algorithms are the standard ones those lists use. Nothing in this repo is copied from those sites.

The practice method is the one in [AlgoExpert and Technical Interviews](https://jackreichert.com/2023/06/23/algoexpert-and-technical-interviews/): about half an hour, walk the prompt, compare a slow solution and a better one by time and memory, then code. If you get stuck, take one hint. If you are still stuck, read the walkthrough, close it, and solve the worksheet again. That essay's working number was about 25 problems before the patterns started to show up in real interviews, and about 50 before they felt comfortable. This set is a cold start: you meet an idea on a small problem, then you build the structure, then you use it. Fluency comes from the drill, timed or not, and from solving a kata again on a blank sheet.

## How to work

Work in this directory. Run `uv sync` once. Then:

```bash
uv run dojo next
uv run dojo show 01
```

`show` prints when you last solved it, then the prompt. The same text is `katas/01-phrase-palindrome/prompt.md`. A kata you have not solved prints `Last solved: never`.

Write your code in `katas/01-phrase-palindrome/solution.py`. Save that file. Run:

```bash
uv run dojo test 01
```

The same kata in JavaScript is `solution.js`:

```bash
uv run dojo test 01 --lang js
```

To compare your sheet with the reference as well as the tests:

```bash
uv run dojo submit 01
uv run dojo submit 01 --lang js
```

`submit` runs the same tests. Each call also runs on the reference. The results have to match. The lesson stays closed. A result the tests accept can still fail here when it differs from the reference. `dojo check` runs the tests on the reference only.

To time your sheet against the reference:

```bash
uv run dojo race 10
uv run dojo race 10 --lang js
```

`race` runs both on the same inputs at a few sizes and prints the ratio. Same growth can still be a constant times slower. A gap that widens as the input grows means your cost is higher. The lesson stays closed, and the solved mark does not change. A list, a string, or a list plus a number can scale. A class, a tree, or a graph has no clock yet.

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
| `reference.py` | Leave it closed. `dojo check` runs the tests on it. `dojo submit` compares your calls with it. |
| `reference.js` | Leave it closed. Same commands with `--lang js`. |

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
uv run dojo redo 01 --all
```

`redo` archives the current sheet under `.dojo/attempts/` when it differs from the stub, adds a line to `.dojo/attempts.jsonl`, then restores the blank sheet and closes the hints. The default sheet is Python. `--lang js` restores `solution.js`. `--all` restores both languages. `dojo list` shows `again` after a passing sheet is archived. `dojo attempts 01` lists those sheets.

## Get sharp

```bash
uv run dojo drill
uv run dojo drill --untimed
uv run dojo drill --pair
uv run dojo drill --pair --untimed
uv run dojo grade
uv run dojo hint 01
uv run dojo hint 01 --all
uv run dojo redo 01
uv run dojo redo 01 --all
uv run dojo patterns
uv run dojo next --pattern "dynamic programming"
```

`drill` starts a round and prints a four-step talk track. One kata uses that kata's minute budget. `--pair` takes the next two open katas and caps a timed round at 45 minutes. `--untimed` keeps the same round and drops the clock and the budget. `grade` runs the tests. A timed round also reports the clock. An untimed round does not.

`hint` reveals one of three nudges. The walkthrough stays closed. `dojo hint 01 --all` opens the three nudges. `redo` archives the current sheet when it differs from the stub, adds a line to `.dojo/attempts.jsonl`, then copies the stub back and closes the hints. `dojo redo 01 --all` does that for Python and JavaScript. A passing sheet counts as one solve. `dojo list` shows `again` while that sheet is blank.

When one kata passes, the command prints the follow-up questions. Answer them out loud. Then open the lesson.

## Catalog

The folder number is the course position. `dojo next` walks that order.

| Id | Kata | Pattern | Level | Minutes |
|---|---|---|---|---|
| 01 | Phrase palindrome | two pointers | easy | 15 |
| 02 | Subsequence | two pointers | easy | 15 |
| 03 | Squared sorted | two pointers | easy | 15 |
| 04 | Widest hold | two pointers | medium | 20 |
| 05 | Caught rain | two pointers | medium | 25 |
| 06 | Products aside | arrays | medium | 25 |
| 07 | Best stretch | dynamic programming | medium | 20 |
| 08 | Lone signal | bits | easy | 15 |
| 09 | Bracket match | stack | easy | 15 |
| 10 | Bubble sort | sorting | easy | 15 |
| 11 | Selection sort | sorting | easy | 15 |
| 12 | Insertion sort | sorting | easy | 20 |
| 13 | Merge sort | sorting | medium | 30 |
| 14 | Merge blocks | intervals | medium | 20 |
| 15 | Splice block | intervals | medium | 25 |
| 16 | Thin schedule | intervals | medium | 25 |
| 17 | Unmakeable change | greedy | easy | 20 |
| 18 | Three sum | two pointers | medium | 30 |
| 19 | First unique | hash map | easy | 15 |
| 20 | Pair sum | hash map | easy | 15 |
| 21 | Chain map | design / hash table | medium | 35 |
| 22 | Grouped labels | hash map | medium | 25 |
| 23 | Unique window | sliding window | medium | 25 |
| 24 | Covering window | sliding window | hard | 35 |
| 25 | Plain search | binary search | easy | 15 |
| 26 | Rotated search | binary search | medium | 25 |
| 27 | Ferry load | search / answer | medium | 30 |
| 28 | Minimum stack | design / stack | medium | 25 |
| 29 | Warmer span | monotonic stack | medium | 25 |
| 30 | Bar span | monotonic stack | hard | 30 |
| 31 | Window peaks | monotonic deque | hard | 30 |
| 32 | Reverse relay | linked list | easy | 20 |
| 33 | Doubly list | design / linked list | medium | 30 |
| 34 | Relay cycle | linked list | easy | 20 |
| 35 | Merge relays | linked list | easy | 20 |
| 36 | Recent cache | design / LRU | medium | 35 |
| 37 | Leaf totals | binary tree | easy | 20 |
| 38 | Ring queue | design / queue | easy | 25 |
| 39 | Row bands | tree bfs | easy | 20 |
| 40 | Search tree | design / search tree | medium | 35 |
| 41 | Even tree | design / search tree | hard | 40 |
| 42 | Closest value | binary search tree | easy | 20 |
| 43 | Ordered tree | binary search tree | medium | 25 |
| 44 | Common lead | binary tree | medium | 25 |
| 45 | Bent path | binary tree | hard | 30 |
| 46 | Flat tree | binary tree | medium | 30 |
| 47 | Prefix tree | trie | medium | 30 |
| 48 | Grid distance | graph bfs | medium | 25 |
| 49 | Mold spread | graph bfs | medium | 25 |
| 50 | Open wings | grid graph | medium | 25 |
| 51 | Quarter turn | matrix | medium | 20 |
| 52 | Minimum heap | design / heap | medium | 30 |
| 53 | Rollout order | topological sort | medium | 30 |
| 54 | Strong circles | graph | hard | 35 |
| 55 | Union find | design / union find | medium | 25 |
| 56 | Extra road | graphs / union find | medium | 25 |
| 57 | Lightest span | graphs / union find | medium | 30 |
| 58 | Heap sort | sorting | medium | 30 |
| 59 | Kth largest | heap / top-k | medium | 20 |
| 60 | Frequent alerts | heap / top-k | medium | 25 |
| 61 | Running median | heap | hard | 30 |
| 62 | Minimum rooms | sweep / heap | medium | 25 |
| 63 | Short codes | heap | medium | 25 |
| 64 | Quick sort | sorting | medium | 30 |
| 65 | Counting sort | sorting | medium | 25 |
| 66 | Radix sort | sorting | medium | 30 |
| 67 | Bucket sort | sorting | medium | 25 |
| 68 | Needle scan | string search | medium | 30 |
| 69 | Power set | backtracking | medium | 30 |
| 70 | Nest pairs | backtracking | medium | 25 |
| 71 | Orderings | backtracking | medium | 30 |
| 72 | Letter path | backtracking | medium | 30 |
| 73 | Quiet sum | dynamic programming | medium | 25 |
| 74 | Rising run | dynamic programming | medium | 30 |
| 75 | Fewest coins | dynamic programming | medium | 30 |
| 76 | Even pack | dynamic programming | medium | 25 |
| 77 | Common thread | dynamic programming | medium | 30 |
| 78 | Edit span | dynamic programming | medium | 30 |
| 79 | Maybe set | design / bloom | medium | 25 |
| 80 | Cheapest route | graph dijkstra | medium | 35 |
| 81 | Refund route | graph bellman-ford | hard | 35 |
| 82 | Guided route | graph a-star | hard | 40 |
| 83 | Pipe flow | graph flow | hard | 40 |

01–09 are the first scans: a phrase, a subsequence, squared values, two water problems, a product of the other values, one running stretch, a lone signal, and brackets.

10–13 are the first sorts you write by hand: bubble, selection, insertion, and merge. The later sorts wait until the idea they use is already in the set.

14–24 are intervals, coins, and maps: merge, splice, a thin schedule, unmakeable change, three sum, first unique, pair sum, a chain map, grouped labels, a unique window, and a covering window.

25–31 are search and stacks: plain search, a rotated list, the ferry, a minimum stack, warmer days, the widest bar span, and window peaks.

32–36 are lists and a cache. Relay cycle, kata 34, is the short one. The walkthrough also covers where the cycle starts.

37–47 are trees, and the queue a level walk needs. Leaf totals come first, then the ring queue, then row bands. After that: a search tree, a balanced tree, the closest value, an ordered-tree check, a common lead, a bent path, a flat encoding, and a prefix tree. A minimum stack is kata 28. An LRU cache is kata 36. The hand-built structures sit beside the problem that uses them. `uv run dojo next --pattern design` lists those worksheets.

48–51 are grids: distance, mold, open wings, and a quarter turn.

52–57 are a heap, a rollout order, strong circles, union-find, the extra road, and the lightest span.

58–63 use that heap: heap sort, the kth largest, frequent alerts, a running median, minimum rooms, and short codes.

64–68 are the remaining sorts and a needle scan: quick, counting, radix, and bucket, then the border scan. Each sort folder has `interview.md`, the lines to say while you write the sort. Start them with `uv run dojo next --pattern sorting`. Python's `sorted` is Timsort. These worksheets do not accept a call to it.

69–72 are choices you build one step at a time: the power set, nest pairs, every ordering, and a letter path.

73–78 are one-row decisions: a quiet sum, a rising run, the fewest coins, an even pack, a common thread, and an edit span. Best stretch, kata 07, is the early running total and carries the same pattern name, so `dojo next --pattern "dynamic programming"` includes it.

79 is a maybe-set.

80–83 are routes: the cheapest toll, a refund that can loop, a guided walk, and pipe flow. After pipe flow, read [When to stop](lessons/when-to-stop.md).

Say the slow version, then the cost, then the better version, before you write code. `uv run dojo drill --pair` is the 45-minute shape.

## System design

System design is a second catalog. It is not part of `dojo next` or `dojo test`.

The map is [system-designs/README.md](system-designs/README.md). Twenty cases, in study order. Each folder adds one difficulty. The last three are decisions about a system that is already running. The prompts and the answers are original. A product sheet opens with one vague line. An operational sheet asks you to sketch first. You ask the clarifying questions, then you design.

Each folder has `question.md` and `answers.md`. The answers file locks the clarifying questions, then gives a basic design, an advanced one, and the principles that design uses. The lessons for those names are [system-designs/principles.md](system-designs/principles.md). They come from [Mithril](https://github.com/jackreichert/mithril): queues, locks, load spreading, and the failure patterns around them.

## Commands

```bash
uv run dojo list          # catalog and which katas you have solved here
uv run dojo next          # first kata not marked solved
uv run dojo show 01       # last solved, then the prompt
uv run dojo attempts      # every archived sheet
uv run dojo attempts 01   # one kata, oldest first
uv run dojo attempts 01 2 # print the second archived sheet
uv run dojo test 01       # pytest against your solution.py
uv run dojo test 01 --lang js   # node tests against your solution.js
uv run dojo submit 01     # same tests, and each call must match the reference
uv run dojo submit 01 --lang js
uv run dojo race 10       # time your sheet against the reference at a few sizes
uv run dojo race 10 --lang js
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
katas/01-phrase-palindrome/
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

Tests load `solution.py`, or `solution.js` when you pass `--lang js`. `uv run dojo check` sets `DOJO_REFERENCE=1` and loads the reference file instead. `uv run dojo submit` sets `DOJO_SUBMIT=1`. The tests still call your sheet, and each call is also checked against the reference. See [How to work](#how-to-work) for the edit loop.

## Requirements

Python 3.11 or newer. This repo pins 3.13 in `.python-version`. `uv sync` installs pytest and the `dojo` command. JavaScript worksheets need Node 20 or newer. Node's built-in test runner runs them. There are no JavaScript dependencies to install.
