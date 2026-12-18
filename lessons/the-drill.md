# The drill

Say these moves before you code, and again when you open a walkthrough. The round already asks for them. This page names the principles underneath. The names come from [Mithril](https://github.com/jackreichert/mithril). A page there is how that framework uses a book. The book is the authority for what the book said.

The sheet is a different lesson. [Write the sheet](write-the-sheet.md) is names, depth, and comments. The twenty system designs use a different list, in [system-designs/principles.md](../system-designs/principles.md).

## The short answer

Say the contract in one sentence. Name two different designs, and say what each one costs. Then code.

That is the pre-flight in [Theme 02, the professional's discipline](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/02-The-Professionals-Discipline.md): edge cases before construction, two designs, and the cost checked on purpose.

## Say the contract first

[Code Complete, chapter 3](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Canon/02-Code-Complete.md), as Theme 02 uses it: prerequisites before construction. The cases belong in writing before the first line.

On a kata the prerequisite is the prompt. What does it return? What is missing? What does it say about a value that stands for itself? One sentence, said out loud, is that list.

## Design it twice

[A Philosophy of Software Design, chapter 11](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Canon/06-A-Philosophy-of-Software-Design.md) says to sketch two or three different designs before you commit. The contrast shows what one sketch hides. Theme 02 makes that a pre-flight check: name the design you refuse, and the reason.

On a kata the first design is the slow one you can already explain. The second is the one you will write. The reason you refuse the first is its cost.

## State the cost

[Theme 02](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/02-The-Professionals-Discipline.md) checks big-O after the writing, on the hot path, under the data you will actually have. The prompt's bound on the input is that data. Say time and extra memory for both designs.

[Constitution Article I](https://github.com/jackreichert/mithril/blob/main/CONSTITUTION.md#article-i--conflict-precedence-the-tie-break-order) puts performance last: correct big-O for a realistic `n`, and the data structure that gives it. [Article II](https://github.com/jackreichert/mithril/blob/main/CONSTITUTION.md#article-ii--code) says the same thing as a write-time rule. [Theme 18](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/18-Performance-and-Operability.md) starts there too: the right algorithm and data structure, then measurement.

## The tension

A round asks you to pick the better cost before you run anything. [Chapter 20 of A Philosophy of Software Design](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Canon/06-A-Philosophy-of-Software-Design.md) and Theme 18 say to profile before you tune.

The choice of design is the big-O and the data structure. A tune is a change inside a design you have not measured. Say the choice. Leave the tune until a measurement names a line.

## What the library does not name

The pattern labels in this catalog, such as sliding window or heap, are this dojo's names for the moves. [Theme 07](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/07-Design-Patterns-with-Restraint.md) is the Gang of Four catalog. That is a different list. A pattern label in `meta.json` is not a Mithril citation.

Deliberate practice is in the library. [The Clean Coder, chapter 6](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Clean-Architecture-Trilogy/09-The-Clean-Coder.md) says to practice on a kata, outside delivery, the way an athlete repeats a skill before the game. A blank sheet is that practice. The chapter does not describe this catalog.

## One example

The question is whether a value appears in a list. You will ask many times.

The contract is yes or no. An empty list is no.

The slow design scans from the start on every question. Time is linear in the list. Extra memory is constant.

The other design puts the list in a set once. Each later question is constant time. The set costs memory linear in the list.

You refuse the scan because the questions repeat. You have not written the function yet.

## Where this lives

- Tutor shape: [skills/tutor.md](https://github.com/jackreichert/mithril/blob/main/skills/tutor.md)
- Theme: [02 — The Professional's Discipline](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/02-The-Professionals-Discipline.md)
- Design it twice: [APOSD chapter 11](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Canon/06-A-Philosophy-of-Software-Design.md)
- Cost, after the design: [Theme 18](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/18-Performance-and-Operability.md) and [Article I.6](https://github.com/jackreichert/mithril/blob/main/CONSTITUTION.md#article-i--conflict-precedence-the-tie-break-order)
- Practice on a blank sheet: [The Clean Coder, chapter 6](https://github.com/jackreichert/mithril/blob/main/Resources/Books/Clean-Architecture-Trilogy/09-The-Clean-Coder.md)

These pages are the library's summaries. The books are the authority for the books' own wording.

## Read next

[Write the sheet](write-the-sheet.md) is the craft of the code, once the tests pass. It follows [Theme 03](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/03-Readable-Code.md).

## Check

You have named one design and its cost. What is the second design, and which number made you refuse the first?
