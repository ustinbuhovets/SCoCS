"""
Lab 4 - Task 2: File I/O and archiving
Description: Read input text, write results, create and inspect ZIP archive
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import os
import zipfile
from datetime import datetime
from typing import List


# ─────────────────────────────────────────────
# READ
# ─────────────────────────────────────────────

def read_text_file(filepath: str, encoding: str = "utf-8") -> str:
    """Read and return the full contents of a text file.

    Args:
        filepath : Path to the source text file.
        encoding : File encoding (default utf-8).

    Returns:
        File contents as a single string.

    Raises:
        FileNotFoundError: If filepath does not exist.
        IOError: On any other read error.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Input file not found: '{filepath}'")
    with open(filepath, "r", encoding=encoding) as fh:
        content = fh.read()
    print(f"[IO] Read {len(content)} chars from '{filepath}'")
    return content


# ─────────────────────────────────────────────
# WRITE
# ─────────────────────────────────────────────

def write_results(filepath: str, report: str, encoding: str = "utf-8") -> None:
    """Write analysis report to a text file.

    Prepends a timestamp header automatically.

    Args:
        filepath : Destination file path.
        report   : Report string to write.
        encoding : File encoding (default utf-8).
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    header = (
        f"Lab 4 — Task 2 — Text Analysis Report\n"
        f"Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        + "=" * 65 + "\n"
    )
    with open(filepath, "w", encoding=encoding) as fh:
        fh.write(header + report)
    print(f"[IO] Results written to '{filepath}'")


# ─────────────────────────────────────────────
# ZIP
# ─────────────────────────────────────────────

def zip_result_file(result_filepath: str, archive_filepath: str) -> None:
    """Compress the results file into a ZIP archive.

    Args:
        result_filepath  : Path to the file that will be archived.
        archive_filepath : Path for the output .zip file.

    Raises:
        FileNotFoundError: If result_filepath does not exist.
    """
    if not os.path.exists(result_filepath):
        raise FileNotFoundError(
            f"Cannot zip: result file not found '{result_filepath}'"
        )
    os.makedirs(os.path.dirname(archive_filepath), exist_ok=True)
    arcname = os.path.basename(result_filepath)
    with zipfile.ZipFile(archive_filepath, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(result_filepath, arcname=arcname)
    print(f"[ZIP] Created archive '{archive_filepath}'  (contains '{arcname}')")


def get_zip_info(archive_filepath: str) -> List[str]:
    """Return formatted information about files inside a ZIP archive.

    Uses zipfile.ZipInfo to read metadata without extracting.

    Args:
        archive_filepath: Path to the .zip file.

    Returns:
        List of formatted info strings, one per archived file.

    Raises:
        FileNotFoundError: If archive does not exist.
    """
    if not os.path.exists(archive_filepath):
        raise FileNotFoundError(f"Archive not found: '{archive_filepath}'")

    info_lines: List[str] = []
    with zipfile.ZipFile(archive_filepath, "r") as zf:
        for info in zf.infolist():
            date_str = "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
                *info.date_time
            )
            info_lines.append(
                f"  File          : {info.filename}\n"
                f"  Size          : {info.file_size:,} bytes\n"
                f"  Compressed    : {info.compress_size:,} bytes\n"
                f"  Compress ratio: "
                f"{100 - info.compress_size / max(info.file_size, 1) * 100:.1f}%\n"
                f"  Modified      : {date_str}\n"
                f"  CRC-32        : {info.CRC:#010x}"
            )
    return info_lines