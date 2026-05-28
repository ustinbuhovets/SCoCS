"""
Lab 4 - Task 2: Interactive menu for text analysis (Variant 8)
Description: User interface for regex-based text analysis
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import os

from .text_analyzer import (
    run_full_analysis,
    get_words_uppercase_and_digits,
    check_password_strength,
    count_sentences,
    count_sentence_types,
    avg_sentence_length_chars,
    avg_word_length,
    count_smileys,
    get_uppercase_only_words,
    get_longest_word_starting_with,
    get_repeated_words,
)
from .file_handler import (
    read_text_file,
    write_results,
    zip_result_file,
    get_zip_info,
)

# ── Default file paths ────────────────────────────────────────────────────────
_BASE          = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
_OUT           = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
DEFAULT_INPUT  = os.path.join(_BASE, "input_text.txt")
DEFAULT_RESULT = os.path.join(_OUT,  "task2_results.txt")
DEFAULT_ARCHIVE= os.path.join(_OUT,  "task2_results.zip")


# ── Input helpers ─────────────────────────────────────────────────────────────

def _input_choice(prompt: str, valid: set) -> str:
    """Loop until a valid choice is entered."""
    while True:
        c = input(prompt).strip().lower()
        if c in valid:
            return c
        print(f"  ✗ Enter one of: {', '.join(sorted(valid))}")


def _input_str(prompt: str) -> str:
    """Loop until a non-empty string is entered."""
    while True:
        v = input(prompt).strip()
        if v:
            return v
        print("  ✗ Input cannot be empty.")


# ── Shared state ──────────────────────────────────────────────────────────────
_TEXT: str = ""


def _require_text() -> bool:
    """Check that text has been loaded; print warning if not."""
    if not _TEXT:
        print("  ✗ No text loaded. Use option 1 to load a file first.")
        return False
    return True


# ── Menu actions ──────────────────────────────────────────────────────────────

def _load_text() -> None:
    global _TEXT
    path = input(f"  Input file path [{DEFAULT_INPUT}]: ").strip()
    if not path:
        path = DEFAULT_INPUT
    try:
        _TEXT = read_text_file(path)
        print(f"  ✓ Loaded {len(_TEXT)} characters, "
              f"{len(_TEXT.splitlines())} lines.")
    except FileNotFoundError as e:
        print(f"  ✗ {e}")


def _show_full_report() -> None:
    if not _require_text():
        return
    report = run_full_analysis(_TEXT)
    print(report)


def _show_uppercase_digit_words() -> None:
    if not _require_text():
        return
    words = get_words_uppercase_and_digits(_TEXT)
    print(f"\n  Words with UPPERCASE letters AND digits ({len(words)} found):")
    if words:
        for w in words:
            print(f"    • {w}")
    else:
        print("    (none)")


def _check_password() -> None:
    while True:
        pwd = _input_str("  Enter password to check (or 'q' to quit): ")
        if pwd.lower() == "q":
            break
        strong, reason = check_password_strength(pwd)
        icon = "✓" if strong else "✗"
        print(f"  [{icon}] {reason}")
        again = _input_choice("  Check another? (y/n): ", {"y", "n"})
        if again == "n":
            break


def _show_sentences() -> None:
    if not _require_text():
        return
    total = count_sentences(_TEXT)
    types = count_sentence_types(_TEXT)
    print(f"\n  Total sentences      : {total}")
    print(f"  Declarative  (.)    : {types['declarative']}")
    print(f"  Interrogative (?)   : {types['interrogative']}")
    print(f"  Exclamatory  (!)    : {types['exclamatory']}")
    print(f"  Avg length (letters): {avg_sentence_length_chars(_TEXT)} chars")


def _show_word_stats() -> None:
    if not _require_text():
        return
    print(f"\n  Avg word length      : {avg_word_length(_TEXT)} chars")

    upper_only = get_uppercase_only_words(_TEXT)
    unique_upper = sorted(set(upper_only))
    print(f"  All-uppercase words  : {len(upper_only)} occurrences — "
          f"{', '.join(unique_upper)}")

    longest, llen = get_longest_word_starting_with(_TEXT, "l")
    if longest:
        print(f"  Longest word with 'l': '{longest}' ({llen} chars)")
    else:
        print("  Longest word with 'l': (none found)")

    repeated = get_repeated_words(_TEXT)
    print(f"  Repeated words       : {len(repeated)} distinct")
    for word, cnt in sorted(repeated.items(), key=lambda x: -x[1])[:10]:
        print(f"    '{word}' — {cnt}×")


def _show_smileys() -> None:
    if not _require_text():
        return
    count, found = count_smileys(_TEXT)
    print(f"\n  Smileys found: {count}")
    if found:
        for s in found:
            print(f"    {s}")


def _save_and_zip() -> None:
    if not _require_text():
        return
    report = run_full_analysis(_TEXT)
    os.makedirs(_OUT, exist_ok=True)
    try:
        write_results(DEFAULT_RESULT, report)
        zip_result_file(DEFAULT_RESULT, DEFAULT_ARCHIVE)
        print(f"\n  Archive info:")
        for line in get_zip_info(DEFAULT_ARCHIVE):
            print(line)
    except Exception as exc:
        print(f"  ✗ Error: {exc}")


# ── Main entry point ──────────────────────────────────────────────────────────

def run() -> None:
    """Entry point for Task 2 interactive session."""
    print("\n" + "═" * 55)
    print("   LAB 4 — TASK 2 — Text Analysis with Regex  (Variant 8)")
    print("═" * 55)

    MENU = """
  ┌──────────────────────────────────────────────────────────┐
  │  1  Load text file                                        │
  │  2  Full analysis report                                  │
  │  3  Words with uppercase + digits  [Var.8 specific]       │
  │  4  Password strength checker      [Var.8 specific]       │
  │  5  Sentence statistics                                   │
  │  6  Word statistics (uppercase / repeat / longest 'l')    │
  │  7  Smiley counter                                        │
  │  8  Save report to file + ZIP                             │
  │  0  Return to main menu                                   │
  └──────────────────────────────────────────────────────────┘"""

    while True:
        print(MENU)
        choice = _input_choice(
            "  Choice : ",
            {"0","1","2","3","4","5","6","7","8"}
        )

        if   choice == "1": _load_text()
        elif choice == "2": _show_full_report()
        elif choice == "3": _show_uppercase_digit_words()
        elif choice == "4": _check_password()
        elif choice == "5": _show_sentences()
        elif choice == "6": _show_word_stats()
        elif choice == "7": _show_smileys()
        elif choice == "8": _save_and_zip()
        elif choice == "0": break