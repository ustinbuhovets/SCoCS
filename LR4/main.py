"""
Lab 4 - Main entry point
Description: Launches any of the 5 tasks for Lab Work 4
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07
"""

import sys


def _input_choice(prompt: str, valid: set) -> str:
    """Prompt until a valid choice is entered."""
    while True:
        c = input(prompt).strip()
        if c in valid:
            return c
        print(f"  ✗ Enter one of: {', '.join(sorted(valid))}")


def main() -> None:
    """Show top-level menu and dispatch to selected task."""
    print("\n" + "═" * 55)
    print("   LABORATORY WORK 4  —  Variant 8")
    print("   Files • Classes • Serialisers • Regex • NumPy")
    print("═" * 55)

    MENU = """
  ┌──────────────────────────────────────────────────────┐
  │  1  Task 1 – Product price tracker (CSV/pickle)      │
  │  2  Task 2 – Text analysis (regex)                   │
  │  3  Task 3 – arcsin series + matplotlib              │
  │  4  Task 4 – Regular pentagon (matplotlib)           │
  │  5  Task 5 – NumPy matrix operations                 │
  │  6  Task 6 – Pandas / Credit Card Fraud dataset      │
  │  0  Exit                                             │
  └──────────────────────────────────────────────────────┘"""

    while True:
        print(MENU)
        choice = _input_choice("  Select task : ", {"0","1","2","3","4","5","6"})

        if choice == "1":
            from task1.task1_main import run
            run()

        elif choice == "2":
            from task2.task2_main import run
            run()

        elif choice == "3":
            from task3.task3_main import run
            run()

        elif choice == "4":
            from task4.task4_main import run
            run()

        elif choice == "5":
            from task5.task5_main import run
            run()

        elif choice == "6":
            from task6.task6_main import run
            run()

        elif choice == "0":
            print("\n  Goodbye!\n")
            sys.exit(0)


if __name__ == "__main__":
    main()