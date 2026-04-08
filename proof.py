"""proof.py — Proof-based games (Games 3–21)."""

import random
from wff import (
    parse, node_str, is_wff, generate_wff, to_english,
    roll_cubes, VARIABLES,
)
from rules import LEVEL_RULES, RULE_HELP, validate_step
from display import (
    clear, title_bar, section, ok, err, info, warn, ask, pause,
    box, wff_str, proof_table, clr,
    BOLD, DIM, BRIGHT_CYAN, BRIGHT_GREEN, BRIGHT_RED, BRIGHT_YELLOW,
)


# ── Puzzle generation ────────────────────────────────────────────────────────

# Pre-made puzzles by game level range.
# Each puzzle: (premises: [str], goal: str, hint: str)
# The game can also generate random puzzles for variety.

PUZZLES = {
    # Games 3-5: Ki, Ko only
    "Ki/Ko": [
        (["p", "q"],           "Kpq",     "Use Ki on both premises."),
        (["Kpq"],             "p",        "Use Ko to extract the left conjunct."),
        (["Kpq"],             "q",        "Use Ko to extract the right conjunct."),
        (["p", "q", "r"],     "Kpr",      "Use Ki to combine p and r."),
        (["Kpq", "r"],        "Kqr",      "Use Ko to get q, then Ki with r."),
        (["KKpqr"],           "p",        "Use Ko twice — first to get Kpq, then p."),
        (["Kpq", "Krs"],      "Kps",      "Extract from both, then combine."),
        (["p", "q"],           "KKpqp",    "Build Kpq first, then K(Kpq)p."),
    ],
    # Games 6-8: + Co (Modus Ponens)
    "Co": [
        (["Cpq", "p"],        "q",        "Apply Modus Ponens (Co)."),
        (["Cpq", "Cqr", "p"], "r",        "Use Co twice: first get q, then r."),
        (["CKpqr", "p", "q"], "r",        "First build Kpq with Ki, then use Co."),
        (["Cpq", "p"],        "Kpq",      "Get q by Co, then combine with Ki."),
        (["Cpq", "Cpr", "p"], "Kqr",      "Use Co twice, then Ki."),
    ],
    # Games 9-11: + Ci (Conditional Proof)
    "Ci": [
        (["p"],                "Cpp",      "Assume p, reiterate p, close sub-proof with Ci."),
        (["Cpq"],             "CKpqq",    "Assume Kpq, use Ko to get p, then Co."),
        ([],                  "CpKpp",    "Assume p, use Ki on p with itself, Ci."),
    ],
    # Games 12-14: + Ai, Ao
    "Ai/Ao": [
        (["p"],               "Apq",      "Use Ai (Addition) on p."),
        (["Apq", "Np"],       "q",        "Use Ao (Disjunctive Syllogism)."),
        (["Apq", "Nq"],       "p",        "Use Ao with Nq."),
        (["Apq", "Cpr", "Np"],"r",        "Use Ao to get q… wait, use the right strategy."),
    ],
    # Games 15-17: + No, Ni
    "No/Ni": [
        (["NNp"],             "p",        "Use No (Double Negation Elimination)."),
        (["NNp", "Cpq"],      "q",        "Eliminate double negation, then Modus Ponens."),
    ],
    # Games 18-21: + Ei, Eo
    "Ei/Eo": [
        (["Epq"],             "Cpq",      "Use Eo to extract one direction."),
        (["Cpq", "Cqp"],      "Epq",      "Use Ei to combine both conditionals."),
        (["Epq", "p"],         "q",        "Use Eo to get Cpq, then Co."),
    ],
}


def _level_to_puzzle_pool(level):
    """Return which puzzle keys are available for a given level."""
    pools = []
    if level >= 3:  pools.append("Ki/Ko")
    if level >= 6:  pools.append("Co")
    if level >= 9:  pools.append("Ci")
    if level >= 12: pools.append("Ai/Ao")
    if level >= 15: pools.append("No/Ni")
    if level >= 18: pools.append("Ei/Eo")
    return pools


def pick_puzzle(level):
    """Pick a random puzzle appropriate for the given level."""
    pools = _level_to_puzzle_pool(level)
    # Prefer puzzles from the newest rule category (so the player practices it)
    if pools:
        newest = pools[-1]
        if random.random() < 0.65 and newest in PUZZLES:
            return random.choice(PUZZLES[newest])
        # Otherwise pick from any available pool
        all_puzzles = []
        for key in pools:
            all_puzzles.extend(PUZZLES.get(key, []))
        if all_puzzles:
            return random.choice(all_puzzles)
    # Fallback
    return (["p", "q"], "Kpq", "Use Ki on both premises.")


# ── Proof game loop ──────────────────────────────────────────────────────────

def proof_game(level):
    """
    Run a proof game at the specified level (3–21).
    Returns the score (based on proof length — fewer lines = higher score).
    """
    available_rules = LEVEL_RULES.get(level, frozenset())
    premises, goal, hint = pick_puzzle(level)

    # Proof state
    lines = []
    line_num = 0
    depth = 0
    assumption_starts = []  # stack of line numbers where assumptions began

    # Add premises
    for p in premises:
        node, _ = parse(p)
        line_num += 1
        lines.append({
            "num": line_num,
            "formula_str": p,
            "node": node,
            "rule": "Premise",
            "refs": [],
            "depth": 0,
            "closed": False,
        })

    # Main loop
    while True:
        _draw_screen(level, goal, available_rules, lines, depth, hint)

        raw = ask("Enter step (or 'help'/'hint'/'quit')").strip()
        if not raw:
            continue

        cmd = raw.lower()
        if cmd == "quit":
            warn("Proof abandoned.")
            pause()
            return 0
        if cmd == "help":
            _show_help(available_rules)
            continue
        if cmd == "hint":
            info(f"Hint: {hint}")
            pause()
            continue
        if cmd == "rules":
            _show_help(available_rules)
            continue

        # ── assume <formula> ──
        if cmd.startswith("assume "):
            fml_str = raw[7:].strip()
            if "Ci" not in available_rules and "Ni" not in available_rules:
                err("Assumptions are not available at this game level.")
                pause()
                continue
            node, errmsg = parse(fml_str)
            if node is None:
                err(f"Invalid formula: {errmsg}")
                pause()
                continue
            depth += 1
            line_num += 1
            lines.append({
                "num": line_num,
                "formula_str": fml_str,
                "node": node,
                "rule": "Assumption",
                "refs": [],
                "depth": depth,
                "closed": False,
            })
            assumption_starts.append(line_num)
            continue

        # ── end (close sub-proof) ──
        if cmd == "end":
            if depth <= 0:
                err("You're not inside a sub-proof.")
                pause()
                continue
            # Mark all lines at current depth as closed
            for ln in lines:
                if ln["depth"] == depth:
                    ln["closed"] = True
            depth -= 1
            if assumption_starts:
                assumption_starts.pop()
            ok("Sub-proof closed.")
            time_module_sleep(0.5)
            continue

        # ── Regular proof line: <formula> <rule> <ref1> <ref2> ... ──
        parts = raw.split()
        if len(parts) < 2:
            err("Format: <formula> <rule> [ref1 ref2 ...]")
            err("Example: Kpq Ki 1 2")
            pause()
            continue

        fml_str = parts[0]
        rule    = parts[1]
        try:
            refs = [int(x) for x in parts[2:]]
        except ValueError:
            err("Reference numbers must be integers.")
            pause()
            continue

        # Validate formula
        node, errmsg = parse(fml_str)
        if node is None:
            err(f"Invalid formula: {errmsg}")
            pause()
            continue

        # Check rule is available
        if rule not in available_rules:
            err(f"Rule '{rule}' is not available at game level {level}.")
            info(f"Available: {', '.join(sorted(available_rules))}")
            pause()
            continue

        # Check refs exist
        for r in refs:
            found = any(ln["num"] == r for ln in lines)
            if not found:
                err(f"Line {r} does not exist.")
                break
        else:
            # Validate the step
            valid, msg = validate_step(lines, fml_str, rule, refs, depth)
            if not valid:
                err(msg)
                pause()
                continue

            # Add the line
            line_num += 1
            lines.append({
                "num": line_num,
                "formula_str": fml_str,
                "node": node,
                "rule": rule,
                "refs": refs,
                "depth": depth,
                "closed": False,
            })
            ok(f"Line {line_num} added.")

            # Check for goal
            if fml_str == goal and depth == 0:
                _draw_screen(level, goal, available_rules, lines, depth, hint)
                return _victory(lines, premises)

            if fml_str == goal and depth > 0:
                warn("You've derived the goal, but you're still inside a sub-proof!")
                warn("Use 'end' to close the sub-proof first.")

            time_module_sleep(0.3)
            continue

        pause()


def time_module_sleep(t):
    import time
    time.sleep(t)


def _draw_screen(level, goal, available_rules, lines, depth, hint):
    clear()
    title_bar(f"PROOF GAME — Level {level}")
    print()

    goal_eng = ""
    gnode, _ = parse(goal)
    if gnode:
        goal_eng = f"  ({to_english(gnode)})"

    box("Goal", [
        f"Prove: {goal}{goal_eng}",
        "",
        f"Rules: {', '.join(sorted(available_rules))}",
        f"Depth: {depth}",
    ])
    print()

    section("Proof")
    proof_table(lines)


def _show_help(available_rules):
    clear()
    title_bar("RULES REFERENCE")
    print()
    for rule in sorted(available_rules):
        if rule in RULE_HELP:
            info(RULE_HELP[rule])
    print()
    section("Commands")
    info("<formula> <rule> <ref1> <ref2> ...  — Add a proof line")
    info("assume <formula>                    — Start a sub-proof (for Ci/Ni)")
    info("end                                 — Close the current sub-proof")
    info("hint                                — Show a hint for this puzzle")
    info("rules                               — Show this help")
    info("quit                                — Abandon proof")
    pause()


def _victory(lines, premises):
    """Show victory screen and return score."""
    n_proof_lines = len(lines) - len(premises)
    score = max(100 - (n_proof_lines - 1) * 10, 10)

    print()
    print(clr("  ╔══════════════════════════════════════╗", BRIGHT_GREEN, BOLD))
    print(clr("  ║         PROOF COMPLETE!              ║", BRIGHT_GREEN, BOLD))
    print(clr("  ╚══════════════════════════════════════╝", BRIGHT_GREEN, BOLD))
    print()
    print(f"  Proof length: {clr(n_proof_lines, BOLD)} step(s)")
    print(f"  Score: {clr(score, BOLD, BRIGHT_GREEN)}")
    print()
    pause()
    return score
