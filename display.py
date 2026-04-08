"""display.py — Terminal display utilities (ANSI colors, boxes, formatting)."""

import shutil

RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
RED     = "\033[31m"
GREEN   = "\033[32m"
YELLOW  = "\033[33m"
BLUE    = "\033[34m"
MAGENTA = "\033[35m"
CYAN    = "\033[36m"
BRIGHT_RED     = "\033[91m"
BRIGHT_GREEN   = "\033[92m"
BRIGHT_YELLOW  = "\033[93m"
BRIGHT_BLUE    = "\033[94m"
BRIGHT_MAGENTA = "\033[95m"
BRIGHT_CYAN    = "\033[96m"

OPERATORS = set("NKACE")


def tw():
    return shutil.get_terminal_size((80, 24)).columns


def clr(text, *codes):
    return "".join(codes) + str(text) + RESET


def clear():
    print("\033[2J\033[H", end="", flush=True)


def title_bar(text):
    w = tw()
    bar = "═" * w
    print(clr(bar, BRIGHT_CYAN, BOLD))
    print(clr(text.center(w), BRIGHT_CYAN, BOLD))
    print(clr(bar, BRIGHT_CYAN, BOLD))


def section(text):
    print()
    print(clr(f"  ── {text} ──", BRIGHT_YELLOW, BOLD))
    print()


def ok(text):
    print(clr(f"  ✓  {text}", BRIGHT_GREEN, BOLD))


def err(text):
    print(clr(f"  ✗  {text}", BRIGHT_RED, BOLD))


def info(text):
    print(clr(f"  ·  {text}", BRIGHT_CYAN))


def warn(text):
    print(clr(f"  !  {text}", YELLOW))


def ask(prompt_text):
    return input(clr(f"\n  ▶  {prompt_text}: ", BRIGHT_YELLOW))


def pause(msg="Press Enter to continue..."):
    input(clr(f"\n  {msg}", DIM))


def box(title, lines, width=None):
    """Draw a Unicode box with a title and content lines."""
    inner = max(
        len(title) + 4,
        max((len(l) for l in lines), default=0) + 4,
        44,
    )
    if width:
        inner = max(inner, width)

    top = "╔" + "═" * inner + "╗"
    mid = "╠" + "═" * inner + "╣"
    bot = "╚" + "═" * inner + "╝"

    print(clr(top, CYAN))
    title_pad = f" {title} ".center(inner)
    print(clr("║", CYAN) + clr(title_pad, BOLD, BRIGHT_CYAN) + clr("║", CYAN))
    print(clr(mid, CYAN))
    for line in lines:
        padded = (" " + line).ljust(inner)
        print(clr("║", CYAN) + padded + clr("║", CYAN))
    print(clr(bot, CYAN))


def wff_str(s):
    """Return a WFF string with colored operators and variables."""
    out = []
    for ch in s:
        if ch in OPERATORS:
            out.append(clr(ch, BRIGHT_MAGENTA, BOLD))
        elif ch.islower():
            out.append(clr(ch, BRIGHT_CYAN))
        else:
            out.append(ch)
    return "".join(out)


def timer_bar(remaining, total, width=38):
    """Return a colored progress bar for countdowns."""
    filled = int(width * max(remaining, 0) / total)
    ratio  = remaining / total
    if   ratio > 0.5: color = BRIGHT_GREEN
    elif ratio > 0.25: color = BRIGHT_YELLOW
    else:              color = BRIGHT_RED
    bar = "█" * filled + "░" * (width - filled)
    return clr(f"[{bar}] {int(remaining):>3}s", color)


def proof_table(lines):
    """Render a formatted proof table."""
    if not lines:
        print(clr("  (no lines yet)", DIM))
        return
    print()
    hdr = f"  {'#':>3}  {'Formula':<24}  {'Rule':<8}  Refs"
    print(clr(hdr, BOLD))
    print(clr("  " + "─" * 52, DIM))
    for ln in lines:
        indent     = "  " * ln["depth"]
        raw_fml    = indent + ln["formula_str"]
        display_fml = indent + wff_str(ln["formula_str"])
        pad        = max(0, 24 - len(raw_fml))
        refs_str   = " ".join(str(r) for r in ln["refs"])
        rule_col   = clr(ln["rule"], BRIGHT_YELLOW)
        refs_col   = clr(refs_str, DIM)
        print(f"  {ln['num']:>3}  {display_fml}{' ' * pad}  {rule_col:<8}  {refs_col}")
    print()
