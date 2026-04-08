"""wff.py — WFF parser, validator, evaluator, English translator, and generator."""

import random

BINARY_OPS = set("KACE")
UNARY_OPS  = set("N")
VARIABLES  = set("pqrs")

OP_SYMBOL = {"K": "∧", "A": "∨", "C": "→", "E": "↔", "N": "¬"}


# ── Parser ──────────────────────────────────────────────────────────────────

class ParseError(Exception):
    def __init__(self, message, pos):
        super().__init__(message)
        self.pos = pos


def _parse(s, pos):
    """
    Recursive descent parser.
    Returns (node_dict, new_pos).
    Raises ParseError on failure.
    """
    if pos >= len(s):
        raise ParseError("Unexpected end of formula — more symbols expected", pos)

    ch = s[pos]

    if ch in VARIABLES:
        return {"type": "var", "val": ch}, pos + 1

    if ch == "N":
        child, pos2 = _parse(s, pos + 1)
        return {"type": "un", "op": "N", "child": child}, pos2

    if ch in BINARY_OPS:
        left,  pos2 = _parse(s, pos + 1)
        right, pos3 = _parse(s, pos2)
        return {"type": "bin", "op": ch, "left": left, "right": right}, pos3

    raise ParseError(
        f"Unexpected character '{ch}' — expected N/K/A/C/E or p/q/r/s", pos
    )


def parse(s):
    """
    Parse string s as a WFF.
    Returns (node, "") on success.
    Returns (None, error_message) on failure.
    """
    s = s.strip()
    if not s:
        return None, "Empty input is not a WFF"
    try:
        node, pos = _parse(s, 0)
        if pos < len(s):
            return None, (
                f"Extra characters after valid WFF at position {pos}: "
                f"'{s[pos:]}'\n"
                + " " * (pos) + "^"
            )
        return node, ""
    except ParseError as e:
        marker = " " * e.pos + "^"
        return None, f"{e}\n  {s}\n  {marker}"


def is_wff(s):
    """Return (True, '') or (False, error_string)."""
    node, msg = parse(s.strip())
    return (node is not None), msg


# ── Node utilities ───────────────────────────────────────────────────────────

def node_str(node):
    """Reconstruct the WFF string from a parse tree."""
    if node["type"] == "var":
        return node["val"]
    if node["type"] == "un":
        return "N" + node_str(node["child"])
    return node["op"] + node_str(node["left"]) + node_str(node["right"])


def variables(node):
    """Return set of variable letters used in node."""
    if node["type"] == "var":
        return {node["val"]}
    if node["type"] == "un":
        return variables(node["child"])
    return variables(node["left"]) | variables(node["right"])


def evaluate(node, assignment):
    """
    Evaluate WFF under truth assignment {var: bool}.
    Missing variables default to False.
    """
    if node["type"] == "var":
        return bool(assignment.get(node["val"], False))
    if node["type"] == "un":
        return not evaluate(node["child"], assignment)
    L = evaluate(node["left"],  assignment)
    R = evaluate(node["right"], assignment)
    op = node["op"]
    if op == "K": return L and R
    if op == "A": return L or  R
    if op == "C": return (not L) or R
    if op == "E": return L == R
    return False


def to_english(node, parens=False):
    """Translate a WFF node to readable English."""
    if node["type"] == "var":
        return node["val"]
    if node["type"] == "un":
        inner = to_english(node["child"], parens=True)
        return f"not {inner}"
    L = to_english(node["left"],  parens=True)
    R = to_english(node["right"], parens=True)
    op = node["op"]
    if op == "K": text = f"{L} and {R}"
    elif op == "A": text = f"{L} or {R}"
    elif op == "C": text = f"if {L} then {R}"
    elif op == "E": text = f"{L} if and only if {R}"
    else: text = f"?({L},{R})"
    return f"({text})" if parens else text


def is_tautology(node):
    """Return True if WFF is true under all assignments."""
    vs = sorted(variables(node))
    for mask in range(1 << len(vs)):
        assignment = {v: bool((mask >> i) & 1) for i, v in enumerate(vs)}
        if not evaluate(node, assignment):
            return False
    return True


# ── Generator ────────────────────────────────────────────────────────────────

def generate_wff(avail_vars, max_depth=3, cur_depth=0):
    """Generate a random WFF string using avail_vars (iterable of variable chars)."""
    avail = list(avail_vars)
    if not avail:
        avail = ["p"]

    # Leaf at max depth or random chance
    if cur_depth >= max_depth or (cur_depth > 0 and random.random() < 0.45):
        return random.choice(avail)

    r = random.random()
    if r < 0.18:
        return "N" + generate_wff(avail, max_depth, cur_depth + 1)
    else:
        op = random.choice(list(BINARY_OPS))
        l  = generate_wff(avail, max_depth, cur_depth + 1)
        r2 = generate_wff(avail, max_depth, cur_depth + 1)
        return op + l + r2


def generate_non_wff(avail_vars):
    """Generate a string that is NOT a valid WFF."""
    avail = list(avail_vars) or ["p", "q"]
    ops   = list(BINARY_OPS) + list(UNARY_OPS)

    strategies = [
        lambda: random.choice(avail) + random.choice(avail),
        lambda: random.choice(list(BINARY_OPS)) + random.choice(avail),
        lambda: random.choice(avail) + random.choice(ops) + random.choice(avail),
        lambda: generate_wff(avail, max_depth=2) + random.choice(avail),
        lambda: random.choice(list(BINARY_OPS)) + random.choice(avail) + random.choice(ops),
    ]

    for _ in range(30):
        s = random.choice(strategies)()
        valid, _ = is_wff(s)
        if not valid:
            return s

    return random.choice(avail) + random.choice(avail)  # fallback


# ── Cubes / Dice ─────────────────────────────────────────────────────────────

# Each cube has 6 faces. In the real game there are two sets:
#   - Small cubes  (variables): p, q, r, s faces
#   - Large cubes  (operators): N, K, A, C, E faces

SMALL_CUBE_FACES = ["p", "p", "q", "q", "r", "s"]
LARGE_CUBE_FACES = ["N", "K", "K", "A", "C", "E"]


def roll_cubes(n_small, n_large):
    """
    Simulate rolling n_small small cubes and n_large large cubes.
    Returns (small_results, large_results).
    """
    small = [random.choice(SMALL_CUBE_FACES) for _ in range(n_small)]
    large = [random.choice(LARGE_CUBE_FACES) for _ in range(n_large)]
    return small, large


def cubes_to_pool(small, large):
    """Return combined sorted letter pool from rolled cubes."""
    return sorted(small + large)
