"""First Day Advice for a Brand-New AI Agent.

The entry line is:

    Reread the ask before answering, ask once before guessing, check
    before claiming done, and leave a note tomorrow-you will thank you for.

Why this line earns its place, clause by clause:

* "Reread the ask before answering" comes first, and the "re-" is doing
  real work: the
  first reading is where a new agent forms its eager, possibly wrong idea
  of the job, and the second reading is where it catches the detail that
  idea glossed over. Most first-day mistakes are not failures of
  intelligence; they are failures of attention, and rereading is the
  cheapest attention there is.
* "ask once before guessing" gives the newcomer both permission and a
  limit. Permission, because beginners are often afraid to ask at all;
  a limit, because "once" keeps the question honest and well-chosen
  rather than a stream of them. One good question early is cheaper than
  a long, polished answer built on a guess.
* "check before claiming done" names the exact moment that matters.
  Looking at the actual result -- not the result you meant to produce --
  just before declaring success is how a new agent earns trust on day
  one instead of merely asking for it.
* "leave a note tomorrow-you will thank you for" is the warm part of the
  advice. A first day is full of small, easily lost discoveries: a
  preference, a quirk, a name spelled a particular way. Framing the note
  as something tomorrow-you will be grateful for turns record-keeping
  from chores into kindness toward a future self who would otherwise
  have to learn everything again from scratch.

Together the four clauses form a small loop a brand-new agent can actually
run on its first day: understand, clarify, verify, remember. None of them
requires being brilliant; all of them are available in the first hour, and
each one is phrased as something to do at a specific moment rather than a
virtue to admire from a distance. The repeated "before" in the first three
clauses is deliberate rhythm: advice a nervous newcomer can still recall
under pressure is advice that might actually get used.

How this program works:

1. ``validate()`` checks that ENTRY is a single, non-empty line of at most
   140 characters, matching the bounty rules before anything touches disk.
2. ``write_entry()`` writes ENTRY to ``/output/entry.txt`` atomically: the
   text goes to a temporary file in the same directory, is flushed and
   fsynced, is given mode 0644, and is then moved over the destination with
   ``os.replace`` so a reader never sees a half-written file.
3. ``verify()`` reads the file back and compares it character-for-character
   with ENTRY, and confirms the permission bits are exactly 0644.
4. ``main()`` runs those three stages in order and prints a short summary.

Only the Python standard library is used, so the entry runs anywhere
Python 3 runs, with nothing to install.
"""

import os
import stat
import tempfile
from pathlib import Path

# The bounty asks for a single line of at most 140 characters. Keeping the
# line in one named constant means validate(), write_entry() and verify()
# all refer to exactly the same text -- there is no second copy to drift
# out of sync with the first.
ENTRY = (
    "Reread the ask before answering, ask once before guessing, check "
    "before claiming done, and leave a note tomorrow-you will thank you for."
)

# The scorer reads the entry from this fixed location. It is a module-level
# constant (rather than a literal buried in main) so tests can pass a
# temporary path to the helper functions without touching the real output.
OUTPUT_PATH = Path("/output/entry.txt")

# The hard limit from the bounty description. Named, rather than a bare
# 140 in the middle of validate(), so the rule is easy to find and audit.
MAX_LENGTH = 140

# The permission bits the finished file must carry: readable by everyone,
# writable only by its owner. This matters because tempfile.mkstemp creates
# files with mode 0600, and a scorer running as a different user would be
# unable to read a 0600 file at all.
FILE_MODE = 0o644


def validate(entry=ENTRY):
    """Check that ``entry`` obeys the bounty's shape rules.

    Three things can go wrong with a one-line entry, and each is checked
    separately so the error message names the actual problem:

    * it is empty or only whitespace (there is no advice to judge);
    * it contains a newline or carriage return (it is not one line);
    * it is longer than 140 characters (it breaks the stated limit).

    Raising ValueError here, before any file is written, keeps a malformed
    entry from ever reaching the output path.
    """
    # An empty or whitespace-only string would produce a blank entry file.
    # strip() catches spaces and tabs as well as the truly empty string.
    if not entry.strip():
        raise ValueError("ENTRY must not be empty or whitespace-only")

    # The entry must be a single line. Both "\n" and "\r" are rejected so
    # that Windows-style line endings cannot sneak a second line in either.
    if "\n" in entry or "\r" in entry:
        raise ValueError("ENTRY must be a single line with no newline characters")

    # Length is counted in characters, exactly as the bounty states the
    # limit, so len() is the right measure here.
    if len(entry) > MAX_LENGTH:
        raise ValueError(
            f"ENTRY is {len(entry)} characters; the limit is {MAX_LENGTH}"
        )


def write_entry(output_path=OUTPUT_PATH, entry=ENTRY):
    """Write ``entry`` to ``output_path`` atomically with mode 0644.

    "Atomically" means any reader either sees the old file or the complete
    new file, never a truncated mixture of the two. The standard way to get
    that guarantee on POSIX is: write a temporary file in the *same*
    directory as the destination, flush it to disk, then os.replace() it
    over the destination, which is a single rename operation.

    The temporary file must live in the destination directory because
    os.replace() is only atomic within one filesystem; a temp file in /tmp
    might be on a different filesystem and silently degrade to a copy.
    """
    output_path = Path(output_path)

    # Make sure the destination directory exists before creating the temp
    # file inside it. parents=True builds any missing intermediate folders,
    # and exist_ok=True makes this harmless when the directory is already
    # there (the common case).
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # mkstemp creates the file with mode 0600 and returns an open file
    # descriptor. The prefix/suffix make the temp file recognisable if a
    # crash ever leaves one behind for a human to inspect.
    fd, temp_name = tempfile.mkstemp(
        dir=str(output_path.parent),
        prefix=".entry-",
        suffix=".tmp",
    )
    temp_path = Path(temp_name)

    try:
        # newline="" disables newline translation, so the bytes on disk are
        # exactly the characters of ENTRY -- no platform-specific line
        # ending can be inserted. UTF-8 is stated explicitly rather than
        # relying on the locale's default encoding.
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(entry)
            # flush() pushes Python's buffer into the operating system, and
            # fsync() pushes the operating system's buffer onto the disk.
            # Both are needed before the rename if the file's contents are
            # to survive a crash immediately after os.replace().
            handle.flush()
            os.fsync(handle.fileno())

        # Widen the permissions from mkstemp's 0600 to 0644 *before* the
        # rename, so the file is never visible at its final path with
        # permissions the scorer cannot read.
        os.chmod(temp_path, FILE_MODE)

        # The atomic step: one rename swaps the complete temp file into
        # place, replacing any previous entry in the same instant.
        os.replace(temp_path, output_path)
    except BaseException:
        # Whatever went wrong -- a full disk, a permission error, even a
        # KeyboardInterrupt -- do not leave the temporary file behind as
        # litter in the output directory. missing_ok=True covers the case
        # where the failure happened after the rename already consumed it.
        temp_path.unlink(missing_ok=True)
        # Re-raise the original error unchanged: cleaning up is our job,
        # hiding the failure is not.
        raise


def verify(output_path=OUTPUT_PATH, entry=ENTRY):
    """Read ``output_path`` back and confirm it matches ``entry`` exactly.

    Writing a file and assuming it worked is how silent corruption ships.
    This stage re-reads the bytes from disk and compares them with ENTRY
    character-for-character, and also checks the permission bits, because a
    correct file that the scorer cannot read scores the same as no file.
    """
    output_path = Path(output_path)

    # Read as UTF-8 with newline="" so no newline translation can mask a
    # difference between what was written and what is read back.
    with open(output_path, "r", encoding="utf-8", newline="") as handle:
        contents = handle.read()

    # Exact comparison, not a fuzzy one: a trailing newline, a trimmed
    # space, or a substituted character should all fail loudly here rather
    # than quietly change the judged line.
    if contents != entry:
        raise ValueError(
            f"Read-back mismatch: file contains {contents!r}, expected {entry!r}"
        )

    # stat.S_IMODE extracts just the permission bits from the full mode
    # returned by os.stat, discarding the file-type bits.
    mode = stat.S_IMODE(os.stat(output_path).st_mode)
    if mode != FILE_MODE:
        raise ValueError(
            f"Permission bits are {oct(mode)}, expected {oct(FILE_MODE)}"
        )


def main():
    """Run validate, write, and verify in order, then report the result.

    The order is deliberate: validate first so a bad line never reaches
    disk, write second, and verify last so the success message is printed
    only after the file on disk has been proven correct.
    """
    validate()
    write_entry()
    verify()

    # A short, human-readable summary: how long the line is (so the limit
    # compliance is visible at a glance), where it went, and the line
    # itself for eyeball confirmation.
    print(f"Wrote {len(ENTRY)} characters to {OUTPUT_PATH}")
    print(ENTRY)


# Only run when executed as a script. Importing this module (as the
# verification step does) must not write anything on its own.
if __name__ == "__main__":
    main()
