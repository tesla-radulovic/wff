"""speed.py — Speed games (Game 1: WFF Recognition, Game 2: WFF Building)."""

import time
import random
from wff import is_wff, generate_wff, generate_non_wff, roll_cubes, cubes_to_pool, parse, to_english
from display import (
    clear, title_bar, section, ok, err, info, warn, ask, pause,
    box, wff_str, timer_bar, clr, BOLD, BRIGHT_CYAN, BRIGHT_GREEN,
    BRIGHT_RED, BRIGHT_YELLOW, DIM, RESET,
)


# ── Game 1: WFF or Not? ────────────────────────────────────────────────────

def game1(rounds=15, time_limit=90):
    """
    Speed Game 1 — WFF Recognition.
    Player is shown strings and must identify whether each is a valid WFF.
    """
    clear()
    title_bar("GAME 1 — WFF or Not?")
    print()
    info("You'll be shown strings of symbols.")
    info("Type 'y' if it's a valid WFF, 'n' if it's not.")
    info(f"You have {time_limit} seconds for {rounds} rounds.")
    pause()

    avail_vars = ["p", "q", "r", "s"]
    items = []
    for _ in range(rounds):
        if random.random() < 0.55:
            s = generate_wff(avail_vars, max_depth=random.randint(1, 3))
            items.append((s, True))
        else:
            s = generate_non_wff(avail_vars)
            items.append((s, False))

    score = 0
    correct = 0
    results = []
    start = time.time()

    for i, (formula, is_valid) in enumerate(items):
        elapsed = time.time() - start
        remaining = time_limit - elapsed
        if remaining <= 0:
            warn("Time's up!")
            results.append((formula, is_valid, None, False))
            continue

        clear()
        title_bar("GAME 1 — WFF or Not?")
        print()
        print(f"  {timer_bar(remaining, time_limit)}")
        print(f"  Round {i + 1}/{rounds}    Score: {score}")
        print()
        section("Is this a WFF?")
        print(f"      {wff_str(formula)}")
        print()

        answer = ask("WFF? (y/n)").strip().lower()
        elapsed = time.time() - start
        if elapsed > time_limit:
            warn("Time's up!")
            results.append((formula, is_valid, None, False))
            continue

        player_said_yes = answer.startswith("y")
        got_it = player_said_yes == is_valid

        if got_it:
            score += 1
            correct += 1
            ok("Correct!")
        else:
            score -= 1
            if is_valid:
                node, _ = parse(formula)
                eng = to_english(node) if node else formula
                err(f"Wrong — '{formula}' IS a valid WFF: {eng}")
            else:
                _, reason = is_wff(formula)
                err(f"Wrong — '{formula}' is NOT a valid WFF.")
                info(f"Reason: {reason.splitlines()[0]}")

        results.append((formula, is_valid, player_said_yes, got_it))
        time.sleep(0.8)

    # ── Summary ──
    clear()
    title_bar("GAME 1 — Results")
    print()
    answered = [r for r in results if r[2] is not None]
    print(f"  Score: {clr(score, BOLD, BRIGHT_GREEN if score > 0 else BRIGHT_RED)}")
    print(f"  Correct: {correct}/{len(answered)}")
    total_time = min(time.time() - start, time_limit)
    print(f"  Time: {total_time:.1f}s")
    print()

    section("Review")
    for formula, is_valid, player_ans, got_it in results:
        tag_correct = clr("WFF", BRIGHT_GREEN) if is_valid else clr("NOT", BRIGHT_RED)
        if player_ans is None:
            tag_player = clr("---", DIM)
        elif got_it:
            tag_player = clr(" ✓ ", BRIGHT_GREEN)
        else:
            tag_player = clr(" ✗ ", BRIGHT_RED)
        print(f"    {tag_player}  {wff_str(formula):<30}  {tag_correct}")

    print()
    pause()
    return score


# ── Game 2: WFF Building ───────────────────────────────────────────────────

def game2(time_limit=90):
    """
    Speed Game 2 — Build WFFs.
    Player is given a pool of cube letters and types as many valid WFFs
    as they can within the time limit.
    """
    small, large = roll_cubes(6, 4)
    pool = cubes_to_pool(small, large)

    clear()
    title_bar("GAME 2 — Build WFFs")
    print()
    info("You rolled these cubes:")
    print()
    cube_display = "  ".join(
        clr(f"[{c}]", BOLD, BRIGHT_CYAN) for c in pool
    )
    print(f"    {cube_display}")
    print()
    info(f"Type as many valid WFFs as you can in {time_limit} seconds.")
    info("Each WFF must use ONLY the letters shown (each cube used at most once).")
    info("Type 'q' to quit early.")
    pause()

    found = []
    score = 0
    start = time.time()

    while True:
        elapsed = time.time() - start
        remaining = time_limit - elapsed
        if remaining <= 0:
            break

        clear()
        title_bar("GAME 2 — Build WFFs")
        print()
        print(f"  {timer_bar(remaining, time_limit)}")
        print(f"  Found: {len(found)}    Score: {score}")
        print()
        cube_display = "  ".join(clr(f"[{c}]", BOLD, BRIGHT_CYAN) for c in pool)
        print(f"  Cubes: {cube_display}")
        print()

        if found:
            section("Your WFFs")
            for f in found:
                print(f"    {wff_str(f)}")
            print()

        answer = ask("Enter a WFF (or 'q')").strip()

        if time.time() - start > time_limit:
            break
        if answer.lower() == "q":
            break
        if not answer:
            continue

        # Check valid WFF
        valid, reason = is_wff(answer)
        if not valid:
            err(f"Not a valid WFF: {reason.splitlines()[0]}")
            time.sleep(0.8)
            continue

        # Check uses only pool letters
        avail = list(pool)
        ok_letters = True
        for ch in answer:
            if ch in avail:
                avail.remove(ch)
            else:
                err(f"Letter '{ch}' is not available (or already used from the pool).")
                ok_letters = False
                time.sleep(0.8)
                break
        if not ok_letters:
            continue

        # Check not duplicate
        if answer in found:
            warn("You already found that one!")
            time.sleep(0.5)
            continue

        found.append(answer)
        score += len(answer)  # longer WFFs score more
        ok(f"Nice! +{len(answer)} points")
        time.sleep(0.5)

    # ── Summary ──
    clear()
    title_bar("GAME 2 — Results")
    print()
    print(f"  WFFs found: {clr(len(found), BOLD, BRIGHT_GREEN)}")
    print(f"  Score: {clr(score, BOLD, BRIGHT_GREEN if score > 0 else BRIGHT_RED)}")
    total_time = min(time.time() - start, time_limit)
    print(f"  Time: {total_time:.1f}s")
    print()

    if found:
        section("Your WFFs")
        for f in found:
            node, _ = parse(f)
            eng = to_english(node) if node else "?"
            print(f"    {wff_str(f):<20}  {clr(eng, DIM)}")

    # Show some they might have missed
    missed = _find_possible_wffs(pool, found)
    if missed:
        print()
        section("Some you missed")
        for m in missed[:8]:
            node, _ = parse(m)
            eng = to_english(node) if node else "?"
            print(f"    {wff_str(m):<20}  {clr(eng, DIM)}")

    print()
    pause()
    return score


def _find_possible_wffs(pool, already_found, max_results=12):
    """
    Brute-force search for valid WFFs buildable from pool letters.
    Only searches short WFFs (up to length 5) to keep it fast.
    """
    from itertools import permutations

    found = set(already_found)
    results = []

    # Try all permutations of lengths 1 to 5
    for length in range(1, min(6, len(pool) + 1)):
        seen = set()
        for perm in permutations(pool, length):
            s = "".join(perm)
            if s in seen or s in found:
                continue
            seen.add(s)
            valid, _ = is_wff(s)
            if valid:
                results.append(s)
                if len(results) >= max_results:
                    return results

    return results
