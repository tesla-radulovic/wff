#!/usr/bin/env python3
"""main.py — WFF'n Proof: The Game of Modern Logic (CLI version)."""

import sys
from display import (
    clear, title_bar, section, ok, err, info, warn, ask, pause,
    box, clr, BOLD, DIM, BRIGHT_CYAN, BRIGHT_GREEN, BRIGHT_YELLOW,
    BRIGHT_MAGENTA,
)


def main():
    while True:
        clear()
        title_bar("WFF'N PROOF — The Game of Modern Logic")
        print()
        print(clr("  A CLI adaptation of Layman Allen's classic logic game (1962)", DIM))
        print()

        section("Menu")
        entries = [
            ("T", "Tutorial",             "Learn the game from scratch"),
            ("1", "Game 1: WFF or Not?",   "Speed — identify valid WFFs"),
            ("2", "Game 2: Build WFFs",    "Speed — construct WFFs from cubes"),
            ("", "", ""),
            ("3", "Proof: Level 3–5",      "Rules: R, Ki, Ko"),
            ("4", "Proof: Level 6–8",      "Rules: + Co (Modus Ponens)"),
            ("5", "Proof: Level 9–11",     "Rules: + Ci (Conditional Proof)"),
            ("6", "Proof: Level 12–14",    "Rules: + Ai, Ao (Disjunction)"),
            ("7", "Proof: Level 15–17",    "Rules: + No, Ni (Negation)"),
            ("8", "Proof: Level 18–21",    "Rules: + Ei, Eo (Equivalence)"),
            ("", "", ""),
            ("Q", "Quit", ""),
        ]

        for key, name, desc in entries:
            if not key:
                print()
                continue
            key_str = clr(f"[{key}]", BOLD, BRIGHT_YELLOW)
            name_str = clr(name, BRIGHT_CYAN) if key != "Q" else clr(name, DIM)
            desc_str = clr(f"  {desc}", DIM) if desc else ""
            print(f"    {key_str}  {name_str}{desc_str}")

        print()
        choice = ask("Choose").strip().upper()

        if choice == "Q":
            clear()
            print(clr("\n  Thanks for playing WFF'n Proof!\n", BRIGHT_CYAN, BOLD))
            break

        elif choice == "T":
            from tutorial import run_tutorial
            run_tutorial()

        elif choice == "1":
            from speed import game1
            score = game1()
            _show_score(score)

        elif choice == "2":
            from speed import game2
            score = game2()
            _show_score(score)

        elif choice in ("3", "4", "5", "6", "7", "8"):
            level = _pick_level(choice)
            if level:
                from proof import proof_game
                score = proof_game(level)
                _show_score(score)

        else:
            err("Invalid choice.")
            pause()


def _pick_level(group_choice):
    """Let the player pick a specific level within a group."""
    ranges = {
        "3": (3, 5,   "R, Ki, Ko"),
        "4": (6, 8,   "R, Ki, Ko, Co"),
        "5": (9, 11,  "R, Ki, Ko, Co, Ci"),
        "6": (12, 14, "R, Ki, Ko, Co, Ci, Ai, Ao"),
        "7": (15, 17, "R, Ki, Ko, Co, Ci, Ai, Ao, No, Ni"),
        "8": (18, 21, "R, Ki, Ko, Co, Ci, Ai, Ao, No, Ni, Ei, Eo"),
    }

    lo, hi, rules = ranges[group_choice]

    clear()
    title_bar(f"Proof Games — Levels {lo}–{hi}")
    print()
    info(f"Available rules: {rules}")
    print()

    for lvl in range(lo, hi + 1):
        diff = ["Beginner", "Intermediate", "Advanced", "Expert"][min(lvl - lo, 3)]
        print(f"    {clr(f'[{lvl}]', BOLD, BRIGHT_YELLOW)}  Level {lvl}  {clr(f'({diff})', DIM)}")

    print()
    choice = ask(f"Pick a level ({lo}–{hi}), or 'b' to go back").strip()

    if choice.lower() == "b":
        return None
    try:
        level = int(choice)
        if lo <= level <= hi:
            return level
        err(f"Please choose between {lo} and {hi}.")
        pause()
        return None
    except ValueError:
        err("Enter a number.")
        pause()
        return None


def _show_score(score):
    """Brief post-game score display (games already show their own results)."""
    pass  # Games handle their own result screens


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(clr("\n\n  Goodbye!\n", DIM))
        sys.exit(0)
    except EOFError:
        print(clr("\n\n  Goodbye!\n", DIM))
        sys.exit(0)
