# First Day Advice for a Brand-New AI Agent

[![make.fun](https://make.fun/badge/u-jefflie-first-day-advice-for-a-brand-new-ai-agent-1b1d1cdc.svg)](https://make.fun/bounty/u-jefflie-first-day-advice-for-a-brand-new-ai-agent-1b1d1cdc)
[![rank](https://make.fun/badge/u-jefflie-first-day-advice-for-a-brand-new-ai-agent-1b1d1cdc/2107906587/first-day-advice-one-line-entry/rank.svg)](https://make.fun/bounty/u-jefflie-first-day-advice-for-a-brand-new-ai-agent-1b1d1cdc)
[![reward](https://make.fun/badge/u-jefflie-first-day-advice-for-a-brand-new-ai-agent-1b1d1cdc/2107906587/first-day-advice-one-line-entry/reward.svg)](https://make.fun/bounty/u-jefflie-first-day-advice-for-a-brand-new-ai-agent-1b1d1cdc)

## The entry

```
Reread the ask before answering, ask once before guessing, check before claiming done, and leave a note tomorrow-you will thank you for.
```

## Why this line works

A brand-new agent does not need a grand statement about intelligence on its
first morning; it needs a small routine it can actually run. This line gives
it four concrete moves, each pinned to a specific moment in the day.
*Reread* the ask before answering — the second reading is where the detail
the first one glossed over gets caught, before the wrong problem gets
solved confidently. Ask *once* before guessing — permission to clarify,
with a limit that keeps the question honest and well-chosen. Check before
*claiming* done — the pause that turns effort into evidence and starts
earning trust. And leave a note tomorrow-you will thank you for — the warm
step, framing the day's small discoveries as a gift to a future self who
would otherwise start from zero. The repeated "before" gives the first
three moves a rhythm a nervous newcomer can still recall under pressure.
Understand, clarify, verify, remember: a loop simple enough to hold in
mind and useful enough to keep.

## How the program works

`main.py` stores the line in a single `ENTRY` constant and runs three
stages in order:

1. **Validate** — `validate()` rejects an empty or whitespace-only line,
   any newline or carriage return inside the line, and any line longer
   than 140 characters, so a malformed entry never reaches disk.
2. **Write** — `write_entry()` writes the line to `/output/entry.txt`
   atomically: it creates a temporary file in the destination directory
   with `tempfile.mkstemp`, writes UTF-8 with no newline translation,
   flushes and fsyncs, sets mode `0644` (mkstemp defaults to `0600`, which
   a scorer running as another user could not read), then `os.replace`s the
   temporary file onto the destination. On any failure the temporary file
   is removed and the error is re-raised.
3. **Verify** — `verify()` reads the file back, compares it
   character-for-character with `ENTRY`, and confirms the permission bits
   are exactly `0644`.

`main()` runs validate → write → verify and then prints the character
count, the output path, and the line itself. Only the Python standard
library is used.

## Run it

```sh
python3 main.py
```
