"""
Lab 4 - Task 2: Text analysis using regular expressions (Variant 8)
Description: Core regex-based analysis functions for text processing
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import re
from collections import Counter
from typing import List, Tuple, Dict


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def get_all_words(text: str) -> List[str]:
    """Extract every alphabetic word token from text.

    Args:
        text: Raw input string.

    Returns:
        List of lowercase word strings.
    """
    return re.findall(r"\b[a-zA-Z]+\b", text)


def get_all_tokens(text: str) -> List[str]:
    """Extract all alphanumeric tokens (letters + digits, no spaces/punct).

    Args:
        text: Raw input string.

    Returns:
        List of alphanumeric token strings.
    """
    return re.findall(r"\b[A-Za-z0-9]+\b", text)


# ─────────────────────────────────────────────
# VARIANT 8 — SPECIFIC TASKS
# ─────────────────────────────────────────────

def get_words_uppercase_and_digits(text: str) -> List[str]:
    """Find all tokens that contain BOTH uppercase letter(s) AND digit(s).

    Regex logic:
        - token  : sequence of alphanumeric chars (\\b[A-Za-z0-9]+\\b)
        - filter : must have >=1 uppercase [A-Z] AND >=1 digit [0-9]

    Args:
        text: Input text.

    Returns:
        List of matching tokens.
    """
    tokens = get_all_tokens(text)
    result = [
        t for t in tokens
        if re.search(r"[A-Z]", t) and re.search(r"[0-9]", t)
    ]
    return result


def check_password_strength(password: str) -> Tuple[bool, str]:
    """Validate password against security rules using a single regex.

    Rules:
        - 8 or more characters total
        - Only English letters, digits, or underscore [A-Za-z0-9_]
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit

    Regex uses lookaheads to enforce all conditions simultaneously:
        ^(?=.*[A-Z])(?=.*[a-z])(?=.*[0-9])[A-Za-z0-9_]{8,}$

    Args:
        password: String to validate.

    Returns:
        Tuple (is_strong: bool, reason: str).
    """
    pattern = re.compile(
        r"^(?=.*[A-Z])(?=.*[a-z])(?=.*[0-9])[A-Za-z0-9_]{8,}$"
    )
    if pattern.match(password):
        return True, "Strong password ✓"

    # Detailed reason for failure
    reasons = []
    if len(password) < 8:
        reasons.append("too short (need ≥8 chars)")
    if re.search(r"[^A-Za-z0-9_]", password):
        reasons.append("contains forbidden characters (only A-Z a-z 0-9 _ allowed)")
    if not re.search(r"[A-Z]", password):
        reasons.append("no uppercase letter")
    if not re.search(r"[a-z]", password):
        reasons.append("no lowercase letter")
    if not re.search(r"[0-9]", password):
        reasons.append("no digit")
    return False, "Weak: " + "; ".join(reasons)


# ─────────────────────────────────────────────
# COMMON TASKS — sentences
# ─────────────────────────────────────────────

def _split_sentences(text: str) -> List[str]:
    """Split text into sentences by . ? ! endings.

    Args:
        text: Input text.

    Returns:
        List of non-empty sentence strings.
    """
    # Split on sentence-ending punctuation, keeping the delimiter
    parts = re.split(r"(?<=[.?!])\s+", text.strip())
    return [s.strip() for s in parts if s.strip()]


def count_sentences(text: str) -> int:
    """Return total number of sentences in the text.

    Args:
        text: Input text.

    Returns:
        Integer count of sentences.
    """
    return len(_split_sentences(text))


def count_sentence_types(text: str) -> Dict[str, int]:
    """Count declarative ('.'), interrogative ('?'), and exclamatory ('!') sentences.

    Args:
        text: Input text.

    Returns:
        Dictionary with keys 'declarative', 'interrogative', 'exclamatory'.
    """
    sentences = _split_sentences(text)
    counts = {"declarative": 0, "interrogative": 0, "exclamatory": 0}
    for s in sentences:
        if s.endswith("?"):
            counts["interrogative"] += 1
        elif s.endswith("!"):
            counts["exclamatory"] += 1
        elif s.endswith("."):
            counts["declarative"] += 1
    return counts


def avg_sentence_length_chars(text: str) -> float:
    """Calculate average sentence length counting only word characters.

    Spaces, punctuation, and non-letter characters are excluded.

    Args:
        text: Input text.

    Returns:
        Float average character count per sentence.
    """
    sentences = _split_sentences(text)
    if not sentences:
        return 0.0
    lengths = [len(re.sub(r"[^a-zA-Z]", "", s)) for s in sentences]
    return round(sum(lengths) / len(lengths), 2)


def avg_word_length(text: str) -> float:
    """Calculate average word length across all words in text.

    Args:
        text: Input text.

    Returns:
        Float average word length in characters.
    """
    words = get_all_words(text)
    if not words:
        return 0.0
    return round(sum(len(w) for w in words) / len(words), 2)


# ─────────────────────────────────────────────
# COMMON TASKS — smileys
# ─────────────────────────────────────────────

def count_smileys(text: str) -> Tuple[int, List[str]]:
    """Count smileys matching the specification.

    Smiley format:
        - Starts with exactly ONE  ';' or ':'
        - Followed by ZERO or more '-' characters
        - Ends with ONE or more of the SAME bracket: ( ) [ ]
        - No other characters inside

    Regex: [;:]-*(?:\\(+|\\)+|\\[+|\\]+)

    Args:
        text: Input text.

    Returns:
        Tuple (count: int, found_smileys: List[str]).
    """
    pattern = re.compile(r"[;:]-*(?:\(+|\)+|\[+|\]+)")
    found = pattern.findall(text)
    return len(found), found


# ─────────────────────────────────────────────
# COMMON TASKS — word statistics (variant 8 set)
# ─────────────────────────────────────────────

def get_uppercase_only_words(text: str) -> List[str]:
    """Find all words consisting ENTIRELY of uppercase letters.

    Args:
        text: Input text.

    Returns:
        List of all-uppercase words (preserving original case).
    """
    return re.findall(r"\b[A-Z]{2,}\b", text)


def get_longest_word_starting_with(text: str, letter: str) -> Tuple[str, int]:
    """Find the longest word starting with a given letter (case-insensitive).

    Args:
        text  : Input text.
        letter: Starting letter to filter by.

    Returns:
        Tuple (word: str, length: int). Empty string if nothing found.
    """
    letter = letter.strip().lower()
    pattern = re.compile(rf"\b[{letter}{letter.upper()}][a-zA-Z]*\b")
    candidates = pattern.findall(text)
    if not candidates:
        return "", 0
    longest = max(candidates, key=len)
    return longest, len(longest)


def get_repeated_words(text: str) -> Dict[str, int]:
    """Find all words that appear more than once in the text.

    Comparison is case-insensitive; original lower-case form is returned.

    Args:
        text: Input text.

    Returns:
        Dictionary {word: count} for words with count > 1.
    """
    words = [w.lower() for w in get_all_words(text)]
    counter = Counter(words)
    return {word: cnt for word, cnt in counter.items() if cnt > 1}


# ─────────────────────────────────────────────
# FULL ANALYSIS RUNNER
# ─────────────────────────────────────────────

def run_full_analysis(text: str) -> str:
    """Run all required analyses and return a formatted report string.

    Covers every bullet point required for Variant 8:
        Common:
            - total sentences
            - sentence type counts
            - average sentence length (chars, words only)
            - average word length
            - smiley count
        Variant 8:
            - words with uppercase letters + digits
            - words consisting entirely of uppercase
            - longest word starting with 'l'
            - repeated words

    Args:
        text: Full input text.

    Returns:
        Multi-line report string ready to print or save.
    """
    lines: List[str] = []
    sep = "=" * 65

    def section(title: str) -> None:
        lines.append("\n" + sep)
        lines.append(f"  {title}")
        lines.append(sep)

    # ── Common: sentences ────────────────────────────────────────────
    section("SENTENCES")
    total = count_sentences(text)
    types = count_sentence_types(text)
    lines.append(f"  Total sentences          : {total}")
    lines.append(f"    Declarative   (.)      : {types['declarative']}")
    lines.append(f"    Interrogative (?)      : {types['interrogative']}")
    lines.append(f"    Exclamatory   (!)      : {types['exclamatory']}")
    lines.append(f"  Avg sentence length (chars, letters only): "
                 f"{avg_sentence_length_chars(text)}")

    # ── Common: words ─────────────────────────────────────────────────
    section("WORDS")
    all_words = get_all_words(text)
    lines.append(f"  Total word tokens        : {len(all_words)}")
    lines.append(f"  Avg word length (chars)  : {avg_word_length(text)}")

    # ── Common: smileys ───────────────────────────────────────────────
    section("SMILEYS")
    smiley_count, smileys = count_smileys(text)
    lines.append(f"  Count: {smiley_count}")
    if smileys:
        lines.append(f"  Found: {', '.join(smileys)}")

    # ── Variant 8: words with uppercase + digits ──────────────────────
    section("VARIANT 8 — Words with UPPERCASE letters AND digits")
    ucase_digit = get_words_uppercase_and_digits(text)
    lines.append(f"  Count: {len(ucase_digit)}")
    if ucase_digit:
        lines.append("  Words:")
        for w in ucase_digit:
            lines.append(f"    • {w}")

    # ── Variant 8: all-uppercase words ────────────────────────────────
    section("VARIANT 8 — Words consisting ENTIRELY of uppercase letters")
    upper_only = get_uppercase_only_words(text)
    lines.append(f"  Count: {len(upper_only)}")
    if upper_only:
        unique_upper = sorted(set(upper_only))
        lines.append(f"  Words: {', '.join(unique_upper)}")

    # ── Variant 8: longest word starting with 'l' ─────────────────────
    section("VARIANT 8 — Longest word starting with 'l'")
    longest, llen = get_longest_word_starting_with(text, "l")
    if longest:
        lines.append(f"  Word: '{longest}'  (length: {llen})")
    else:
        lines.append("  No words starting with 'l' found.")

    # ── Variant 8: repeated words ─────────────────────────────────────
    section("VARIANT 8 — Repeated words")
    repeated = get_repeated_words(text)
    if repeated:
        sorted_rep = sorted(repeated.items(), key=lambda x: -x[1])
        lines.append(f"  Count of distinct repeated words: {len(repeated)}")
        for word, cnt in sorted_rep:
            lines.append(f"    '{word}'  — {cnt} times")
    else:
        lines.append("  No repeated words found.")

    lines.append("\n" + sep + "\n")
    return "\n".join(lines)