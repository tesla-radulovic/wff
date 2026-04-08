"""rules.py — Inference rules and their validators."""

from wff import node_str, parse, variables

# ── Rule availability by game level ─────────────────────────────────────────

LEVEL_RULES = {
    1:  frozenset(),   # Speed: WFF recognition
    2:  frozenset(),   # Speed: WFF building
    3:  frozenset({"R", "Ki", "Ko"}),
    4:  frozenset({"R", "Ki", "Ko"}),
    5:  frozenset({"R", "Ki", "Ko"}),
    6:  frozenset({"R", "Ki", "Ko", "Co"}),
    7:  frozenset({"R", "Ki", "Ko", "Co"}),
    8:  frozenset({"R", "Ki", "Ko", "Co"}),
    9:  frozenset({"R", "Ki", "Ko", "Co", "Ci"}),
    10: frozenset({"R", "Ki", "Ko", "Co", "Ci"}),
    11: frozenset({"R", "Ki", "Ko", "Co", "Ci"}),
    12: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao"}),
    13: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao"}),
    14: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao"}),
    15: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao", "No"}),
    16: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao", "No", "Ni"}),
    17: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao", "No", "Ni"}),
    18: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao", "No", "Ni", "Ei", "Eo"}),
    19: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao", "No", "Ni", "Ei", "Eo"}),
    20: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao", "No", "Ni", "Ei", "Eo"}),
    21: frozenset({"R", "Ki", "Ko", "Co", "Ci", "Ai", "Ao", "No", "Ni", "Ei", "Eo"}),
}

RULE_HELP = {
    "R":  "Reiteration   — from line n (φ), write φ again.  Usage: φ  R  n",
    "Ki": "Conj-In       — from lines n (φ) and m (ψ), write Kφψ.  Usage: Kφψ  Ki  n m",
    "Ko": "Conj-Out      — from line n (Kφψ), write φ or ψ.  Usage: φ  Ko  n",
    "Co": "Modus Ponens  — from lines n (Cφψ) and m (φ), write ψ.  Usage: ψ  Co  n m",
    "Ci": "Cond-Proof    — after closing a sub-proof [assume φ … ψ], write Cφψ.  Usage: Cφψ  Ci  a b",
    "Ai": "Disj-In       — from line n (φ), write Aφψ or Aψφ for any WFF ψ.  Usage: Aφψ  Ai  n",
    "Ao": "Disj-Syl      — from lines n (Aφψ) and m (Nφ), write ψ.  Usage: ψ  Ao  n m",
    "No": "Double-Neg    — from line n (NNφ), write φ.  Usage: φ  No  n",
    "Ni": "Neg-In (RAA)  — after closing a sub-proof [assume φ … Kψ(Nψ)], write Nφ.  Usage: Nφ  Ni  a b",
    "Ei": "Equiv-In      — from lines n (Cφψ) and m (Cψφ), write Eφψ.  Usage: Eφψ  Ei  n m",
    "Eo": "Equiv-Out     — from line n (Eφψ), write Cφψ or Cψφ.  Usage: Cφψ  Eo  n",
}


# ── Helpers ──────────────────────────────────────────────────────────────────

def _get(lines, num):
    """Return the proof line dict with line number num, or None."""
    for ln in lines:
        if ln["num"] == num:
            return ln
    return None


def _accessible(lines, ref_num, current_depth):
    """
    A line is accessible if it is at depth ≤ current_depth
    AND it is not inside a closed sub-proof (i.e. its depth was
    already discharged before reaching current_depth).
    We track this via the 'closed' flag set when a sub-proof ends.
    """
    ln = _get(lines, ref_num)
    if ln is None:
        return False
    return not ln.get("closed", False) and ln["depth"] <= current_depth


# ── Rule validators ──────────────────────────────────────────────────────────
# Each function signature:  validate_XY(lines, fml_str, fml_node, refs, depth)
#   lines    — list of proof line dicts built so far
#   fml_str  — the formula string the player entered
#   fml_node — parsed node of fml_str
#   refs     — list of int line numbers cited
#   depth    — current sub-proof depth
# Returns (ok: bool, message: str)


def validate_R(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 1:
        return False, "R needs exactly 1 reference line."
    if not _accessible(lines, refs[0], depth):
        return False, f"Line {refs[0]} is not accessible from the current scope."
    ln = _get(lines, refs[0])
    if ln["formula_str"] != fml_str:
        return False, f"R: formula must exactly match line {refs[0]} ({ln['formula_str']})."
    return True, ""


def validate_Ki(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 2:
        return False, "Ki needs exactly 2 reference lines."
    for r in refs:
        if not _accessible(lines, r, depth):
            return False, f"Line {r} is not accessible from the current scope."
    ln1, ln2 = _get(lines, refs[0]), _get(lines, refs[1])
    expected = "K" + ln1["formula_str"] + ln2["formula_str"]
    if fml_str != expected:
        return False, (
            f"Ki: from lines {refs[0]} and {refs[1]} "
            f"the result must be {expected}, got {fml_str}."
        )
    return True, ""


def validate_Ko(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 1:
        return False, "Ko needs exactly 1 reference line."
    if not _accessible(lines, refs[0], depth):
        return False, f"Line {refs[0]} is not accessible from the current scope."
    ln = _get(lines, refs[0])
    node = ln["node"]
    if node["type"] != "bin" or node["op"] != "K":
        return False, f"Ko: line {refs[0]} must be a conjunction (K-formula)."
    left_s  = node_str(node["left"])
    right_s = node_str(node["right"])
    if fml_str in (left_s, right_s):
        return True, ""
    return False, (
        f"Ko: from line {refs[0]} ({ln['formula_str']}) "
        f"you may derive '{left_s}' or '{right_s}', not '{fml_str}'."
    )


def validate_Co(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 2:
        return False, "Co (Modus Ponens) needs exactly 2 reference lines."
    for r in refs:
        if not _accessible(lines, r, depth):
            return False, f"Line {r} is not accessible from the current scope."
    ln1, ln2 = _get(lines, refs[0]), _get(lines, refs[1])
    for cond, ant in [(ln1, ln2), (ln2, ln1)]:
        n = cond["node"]
        if n["type"] == "bin" and n["op"] == "C":
            ant_s = node_str(n["left"])
            con_s = node_str(n["right"])
            if ant["formula_str"] == ant_s:
                if fml_str == con_s:
                    return True, ""
                return False, (
                    f"Co: from C({ant_s})({con_s}) and {ant_s}, "
                    f"the result must be '{con_s}', not '{fml_str}'."
                )
    return False, (
        "Co: one reference must be a conditional Cφψ and the other must be its antecedent φ."
    )


def validate_Ci(lines, fml_str, fml_node, refs, depth):
    """
    Ci is used AFTER closing a sub-proof.
    refs = [assumption_line_num, last_line_of_subproof_num]
    The sub-proof must be closed (assumption.closed == True).
    The formula must be C(assumption)(last_line).
    """
    if len(refs) != 2:
        return False, "Ci needs exactly 2 references: the assumption line and the conclusion line."
    assume_ln = _get(lines, refs[0])
    concl_ln  = _get(lines, refs[1])
    if assume_ln is None:
        return False, f"Line {refs[0]} does not exist."
    if concl_ln is None:
        return False, f"Line {refs[1]} does not exist."
    if assume_ln["rule"] != "Assumption":
        return False, f"Line {refs[0]} must be an Assumption line (used to open the sub-proof)."
    if not assume_ln.get("closed", False):
        return False, "The sub-proof starting at that assumption has not been closed yet (use 'end')."
    expected = "C" + assume_ln["formula_str"] + concl_ln["formula_str"]
    if fml_str != expected:
        return False, (
            f"Ci: assuming {assume_ln['formula_str']} and deriving "
            f"{concl_ln['formula_str']}, the result must be '{expected}'."
        )
    return True, ""


def validate_Ai(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 1:
        return False, "Ai needs exactly 1 reference line."
    if not _accessible(lines, refs[0], depth):
        return False, f"Line {refs[0]} is not accessible from the current scope."
    ln = _get(lines, refs[0])
    if fml_node["type"] != "bin" or fml_node["op"] != "A":
        return False, "Ai: the result must be a disjunction (A-formula)."
    left_s  = node_str(fml_node["left"])
    right_s = node_str(fml_node["right"])
    src = ln["formula_str"]
    if src in (left_s, right_s):
        return True, ""
    return False, (
        f"Ai: '{src}' must appear as one of the disjuncts in '{fml_str}'."
    )


def validate_Ao(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 2:
        return False, "Ao needs exactly 2 references: a disjunction and a negated disjunct."
    for r in refs:
        if not _accessible(lines, r, depth):
            return False, f"Line {r} is not accessible from the current scope."
    ln1, ln2 = _get(lines, refs[0]), _get(lines, refs[1])
    for disj, neg in [(ln1, ln2), (ln2, ln1)]:
        dn = disj["node"]
        nn = neg["node"]
        if dn["type"] == "bin" and dn["op"] == "A":
            left_s  = node_str(dn["left"])
            right_s = node_str(dn["right"])
            if nn["type"] == "un" and nn["op"] == "N":
                neg_inner = node_str(nn["child"])
                if neg_inner == left_s and fml_str == right_s:
                    return True, ""
                if neg_inner == right_s and fml_str == left_s:
                    return True, ""
    return False, (
        "Ao: one reference must be a disjunction Aφψ and the other must be Nφ or Nψ."
    )


def validate_No(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 1:
        return False, "No (Double Negation) needs exactly 1 reference line."
    if not _accessible(lines, refs[0], depth):
        return False, f"Line {refs[0]} is not accessible from the current scope."
    ln = _get(lines, refs[0])
    n = ln["node"]
    if n["type"] != "un" or n["op"] != "N":
        return False, f"No: line {refs[0]} must start with N (a negation)."
    if n["child"]["type"] != "un" or n["child"]["op"] != "N":
        return False, f"No: line {refs[0]} must be a double negation NNφ."
    inner = node_str(n["child"]["child"])
    if fml_str != inner:
        return False, f"No: from NN{inner} the result must be '{inner}', not '{fml_str}'."
    return True, ""


def validate_Ni(lines, fml_str, fml_node, refs, depth):
    """
    Ni (Reductio ad Absurdum):
    refs = [assumption_line_num, contradiction_line_num]
    The assumption sub-proof must be closed.
    The contradiction line must be a conjunction Kφ(Nφ).
    The result must be N(assumption_formula).
    """
    if len(refs) != 2:
        return False, "Ni needs 2 references: the assumption line and a contradiction (Kφ(Nφ)) line."
    assume_ln = _get(lines, refs[0])
    contra_ln = _get(lines, refs[1])
    if assume_ln is None: return False, f"Line {refs[0]} does not exist."
    if contra_ln is None: return False, f"Line {refs[1]} does not exist."
    if assume_ln["rule"] != "Assumption":
        return False, f"Line {refs[0]} must be an Assumption line."
    if not assume_ln.get("closed", False):
        return False, "The sub-proof has not been closed yet (use 'end')."
    cn = contra_ln["node"]
    if not (cn["type"] == "bin" and cn["op"] == "K"):
        return False, f"Line {refs[1]} must be a conjunction Kφ(Nφ) (a contradiction)."
    left_s  = node_str(cn["left"])
    right_s = node_str(cn["right"])
    is_contra = (
        (cn["right"]["type"] == "un" and cn["right"]["op"] == "N" and node_str(cn["right"]["child"]) == left_s)
        or
        (cn["left"]["type"]  == "un" and cn["left"]["op"]  == "N" and node_str(cn["left"]["child"])  == right_s)
    )
    if not is_contra:
        return False, f"Line {refs[1]} ({contra_ln['formula_str']}) is not a contradiction of the form Kφ(Nφ)."
    expected = "N" + assume_ln["formula_str"]
    if fml_str != expected:
        return False, f"Ni: result must be '{expected}', not '{fml_str}'."
    return True, ""


def validate_Ei(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 2:
        return False, "Ei needs exactly 2 reference lines (Cφψ and Cψφ)."
    for r in refs:
        if not _accessible(lines, r, depth):
            return False, f"Line {r} is not accessible from the current scope."
    ln1, ln2 = _get(lines, refs[0]), _get(lines, refs[1])
    for c1, c2 in [(ln1, ln2), (ln2, ln1)]:
        n1, n2 = c1["node"], c2["node"]
        if n1["type"] == "bin" and n1["op"] == "C" and n2["type"] == "bin" and n2["op"] == "C":
            a1, b1 = node_str(n1["left"]), node_str(n1["right"])
            a2, b2 = node_str(n2["left"]), node_str(n2["right"])
            if a1 == b2 and b1 == a2:
                expected = "E" + a1 + b1
                if fml_str == expected:
                    return True, ""
                return False, f"Ei: from C{a1}{b1} and C{b1}{a1}, the result must be '{expected}'."
    return False, "Ei: the two references must be Cφψ and Cψφ."


def validate_Eo(lines, fml_str, fml_node, refs, depth):
    if len(refs) != 1:
        return False, "Eo needs exactly 1 reference line (an E-formula)."
    if not _accessible(lines, refs[0], depth):
        return False, f"Line {refs[0]} is not accessible from the current scope."
    ln = _get(lines, refs[0])
    n = ln["node"]
    if n["type"] != "bin" or n["op"] != "E":
        return False, f"Eo: line {refs[0]} must be an equivalence (E-formula)."
    left_s  = node_str(n["left"])
    right_s = node_str(n["right"])
    opt1 = "C" + left_s + right_s
    opt2 = "C" + right_s + left_s
    if fml_str in (opt1, opt2):
        return True, ""
    return False, f"Eo: from E{left_s}{right_s} you may derive '{opt1}' or '{opt2}', not '{fml_str}'."


# ── Dispatch table ────────────────────────────────────────────────────────────

VALIDATORS = {
    "R":  validate_R,
    "Ki": validate_Ki,
    "Ko": validate_Ko,
    "Co": validate_Co,
    "Ci": validate_Ci,
    "Ai": validate_Ai,
    "Ao": validate_Ao,
    "No": validate_No,
    "Ni": validate_Ni,
    "Ei": validate_Ei,
    "Eo": validate_Eo,
}


def validate_step(lines, fml_str, rule, refs, depth):
    """
    Validate a proof step.
    Returns (ok: bool, message: str).
    """
    fml_node, err = parse(fml_str)
    if fml_node is None:
        return False, f"Formula parse error: {err}"

    if rule not in VALIDATORS:
        return False, f"Unknown rule '{rule}'."

    return VALIDATORS[rule](lines, fml_str, fml_node, refs, depth)
