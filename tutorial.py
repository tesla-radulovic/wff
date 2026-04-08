"""tutorial.py — Interactive tutorial teaching WFFs and proof concepts."""

from wff import is_wff, parse, to_english, generate_wff, generate_non_wff, VARIABLES
from display import (
    clear, title_bar, section, ok, err, info, warn, ask, pause,
    box, wff_str, clr,
    BOLD, DIM, BRIGHT_CYAN, BRIGHT_GREEN, BRIGHT_MAGENTA, BRIGHT_YELLOW,
)


# ── Tutorial pages ───────────────────────────────────────────────────────────

def run_tutorial():
    """Run the full interactive tutorial."""
    chapters = [
        ("Chapter 1: What is a WFF?",          _chapter1),
        ("Chapter 2: Prefix Notation",          _chapter2),
        ("Chapter 3: Reading & Building WFFs",  _chapter3),
        ("Chapter 4: Introduction to Proofs",   _chapter4),
        ("Chapter 5: Inference Rules",          _chapter5),
    ]

    clear()
    title_bar("WFF'N PROOF — Tutorial")
    print()
    print(clr("""
    Welcome to WFF'n Proof!

    WFF stands for "Well-Formed Formula" (rhymes with "woof").
    This game teaches symbolic logic through hands-on practice.

    Created by Layman E. Allen in 1962, the game has been
    described as having "the complexity of chess and the
    excitement of poker."

    This tutorial will teach you everything you need to play.
    """, BRIGHT_CYAN))
    print()
    info("Chapters:")
    for i, (name, _) in enumerate(chapters):
        info(f"  {i + 1}. {name}")
    print()
    info("Type 'skip' at any exercise to skip it.")
    info("Type 'quit' at any prompt to exit the tutorial.")
    pause()

    for name, chapter_fn in chapters:
        result = chapter_fn()
        if result == "quit":
            return


# ── Chapter 1: What is a WFF? ───────────────────────────────────────────────

def _chapter1():
    # Page 1: Intro
    clear()
    title_bar("Chapter 1: What is a WFF?")
    print("""
  In logic, a WFF (Well-Formed Formula) is a string of symbols
  that follows specific grammar rules — like how a sentence in
  English must follow grammar rules to make sense.

  "The cat sat" is grammatical English.
  "Cat the sat" is not.

  Similarly, "Kpq" is a valid WFF but "pKq" is not.

  WFFs are built from two kinds of symbols:

    VARIABLES:   p  q  r  s
      These stand for propositions (statements that are true or false).

    OPERATORS:   N  K  A  C  E
      These combine propositions into larger formulas.
    """)
    pause()

    # Page 2: Variables
    clear()
    title_bar("Chapter 1: Variables")
    print("""
  The variables p, q, r, and s are the simplest WFFs.

  Each variable stands for a proposition:
    p might mean "It is raining"
    q might mean "I have an umbrella"
    r might mean "I will get wet"
    s might mean "I will stay dry"

  A single variable by itself is already a valid WFF!
    """)

    result = _quiz(
        "Which of these is a variable? (a) K  (b) p  (c) Np",
        "b",
        "p is a variable. K is an operator, and Np is a formula."
    )
    if result == "quit": return "quit"

    # Page 3: Operators
    clear()
    title_bar("Chapter 1: The Operators")
    print()
    box("Logical Operators", [
        "",
        "  N φ       NOT φ              (negation, 1 argument)",
        "",
        "  K φ ψ     φ AND ψ            (conjunction, 2 arguments)",
        "  A φ ψ     φ OR ψ             (disjunction, 2 arguments)",
        "  C φ ψ     IF φ THEN ψ        (conditional, 2 arguments)",
        "  E φ ψ     φ IF AND ONLY IF ψ (biconditional, 2 arguments)",
        "",
    ], width=60)
    print("""
  N is the only UNARY operator (takes 1 argument).
  K, A, C, E are BINARY operators (take 2 arguments).

  The operator always comes FIRST (before its arguments).
  This is called "prefix notation" or "Polish notation."
    """)

    result = _quiz(
        "How many arguments does K take?",
        "2",
        "K (AND) is a binary operator — it takes 2 arguments."
    )
    if result == "quit": return "quit"

    # Page 4: Simple WFF examples
    clear()
    title_bar("Chapter 1: Simple WFFs")
    print()
    examples = [
        ("p",    "p is a variable, so it's a WFF"),
        ("Np",   "N takes one WFF (p), so Np is a WFF"),
        ("Kpq",  "K takes two WFFs (p and q), so Kpq is a WFF"),
        ("Cpq",  "C takes two WFFs (p and q), so Cpq is a WFF"),
        ("CpNq", "C takes p and Nq — both WFFs, so CpNq is a WFF"),
    ]
    for wff, explanation in examples:
        print(f"    {wff_str(wff):<12}  {clr(explanation, DIM)}")
    print()
    print("  NON-WFFs:")
    non_examples = [
        ("pq",   "Two variables with no operator"),
        ("Kp",   "K needs 2 arguments, only got 1"),
        ("pKq",  "Operator must come FIRST (prefix), not between"),
    ]
    for wff, explanation in non_examples:
        print(f"    {wff_str(wff):<12}  {clr(explanation, DIM)}")
    print()

    result = _quiz(
        "Is 'Apq' a valid WFF? (y/n)",
        "y",
        "Apq is A(p)(q) = 'p or q' — a valid WFF!"
    )
    if result == "quit": return "quit"

    result = _quiz(
        "Is 'KNp' a valid WFF? (y/n)",
        "n",
        "K needs 2 arguments but only has 1 (Np). 'KNpq' would be valid."
    )
    if result == "quit": return "quit"


# ── Chapter 2: Prefix Notation ──────────────────────────────────────────────

def _chapter2():
    clear()
    title_bar("Chapter 2: Prefix Notation")
    print("""
  You might be used to writing "p AND q" or "p ∧ q" with the
  operator IN BETWEEN the arguments. That's called INFIX notation.

  WFF'n Proof uses PREFIX notation (also called Polish notation),
  where the operator comes BEFORE its arguments:

      Infix              Prefix (WFF)
    ─────────────────────────────────
      p AND q            Kpq
      p OR q             Apq
      IF p THEN q        Cpq
      NOT p              Np
      (p AND q) OR r     AKpqr
      p AND (q OR r)     KpAqr

  The beauty of prefix notation: NO PARENTHESES NEEDED!
  The structure is always unambiguous.
    """)
    pause()

    # Page 2: Parsing walkthrough
    clear()
    title_bar("Chapter 2: How to Parse a WFF")
    print("""
  Let's parse  CKpqr  step by step:

    C K p q r
    ^               C is a binary op — needs 2 WFF arguments

    C [K p q] r
      ^             K is a binary op — needs 2 WFF arguments

    C [K [p] [q]] r
        ^   ^       p and q are variables (WFFs by themselves)

    C [Kpq] [r]
            ^       r is a variable (WFF by itself)

  So C takes two arguments:
    First:  Kpq   (p AND q)
    Second: r

  Result: "IF (p AND q) THEN r"
    """)
    pause()

    # Page 3: Exercise
    clear()
    title_bar("Chapter 2: Practice")
    print("""
  Parse this WFF:   AKpqNr

    A takes two arguments:
      First:  Kpq     (p AND q)
      Second: Nr      (NOT r)

  So the full meaning is: "(p AND q) OR (NOT r)"
    """)

    result = _quiz(
        "How many variables does 'AKpqNr' contain? (type a number)",
        "3",
        "The variables are p, q, and r — three total."
    )
    if result == "quit": return "quit"

    result = _quiz(
        "What is the main (outermost) operator of 'CKpqArs'?",
        "C",
        "C is the first symbol, so it's the main operator: IF (Kpq) THEN (Ars)."
    )
    if result == "quit": return "quit"


# ── Chapter 3: Reading & Building Practice ───────────────────────────────────

def _chapter3():
    clear()
    title_bar("Chapter 3: Reading WFFs")
    print()
    translations = [
        ("Kpq",     "p and q"),
        ("Cpq",     "if p then q"),
        ("Np",      "not p"),
        ("ANpq",    "(not p) or q"),
        ("CKpqr",   "if (p and q) then r"),
        ("EpNq",    "p if and only if (not q)"),
        ("KCpqCqp", "(if p then q) and (if q then p)"),
    ]
    for wff, eng in translations:
        print(f"    {wff_str(wff):<16}  =  {clr(eng, BRIGHT_CYAN)}")
    print()
    pause()

    # Interactive: translate a WFF
    clear()
    title_bar("Chapter 3: Translation Exercise")
    print()
    print(f"  What does {wff_str('CpKqr')} mean in English?")
    print()
    print("    a) (if p then q) and r")
    print("    b) if p then (q and r)")
    print("    c) if (p then q) and r")
    print()

    result = _quiz("Type a, b, or c", "b", "Cpq means 'if p then q', so CpKqr = 'if p then (q and r)'.")
    if result == "quit": return "quit"

    # Interactive: is this a WFF?
    clear()
    title_bar("Chapter 3: WFF Check")
    print()
    test_cases = [
        ("KpAqr",  True),
        ("NKpq",   True),
        ("pNq",    False),
        ("CApqNr", True),
        ("AKp",    False),
    ]
    for formula, valid in test_cases:
        print(f"  Is  {wff_str(formula)}  a valid WFF?")
        result = _quiz("(y/n)", "y" if valid else "n",
                       f"{'Yes' if valid else 'No'} — {formula} is {'a valid WFF' if valid else 'NOT a valid WFF'}.")
        if result == "quit": return "quit"
        print()


# ── Chapter 4: Introduction to Proofs ────────────────────────────────────────

def _chapter4():
    clear()
    title_bar("Chapter 4: Introduction to Proofs")
    print("""
  In proof-based games (Games 3 and up), you'll construct
  logical PROOFS — step-by-step derivations that start from
  given PREMISES and arrive at a GOAL.

  A proof is a numbered list of lines. Each line has:
    1. A formula (a WFF)
    2. A justification (which rule you used)
    3. References (which earlier lines you used)

  Example proof — Goal: derive q from premises p and Cpq

    #   Formula    Rule      Refs
   ─────────────────────────────────
    1   p          Premise
    2   Cpq        Premise
    3   q          Co        2 1

  Line 3 uses "Co" (Modus Ponens):
    From Cpq (if p then q) and p, we conclude q.
    """)
    pause()

    clear()
    title_bar("Chapter 4: How to Enter Proof Steps")
    print("""
  When playing, you type each step in this format:

      <formula>  <rule>  <ref1>  <ref2> ...

  Examples:
      Kpq Ki 1 2        — Build Kpq using Ki (Conjunction In) on lines 1,2
      p Ko 3             — Extract p using Ko (Conjunction Out) on line 3
      q Co 2 1           — Derive q using Co (Modus Ponens) on lines 2,1

  Other commands:
      assume p           — Start a sub-proof with assumption p
      end                — Close the current sub-proof
      help               — Show available rules
      hint               — Get a hint for the current puzzle
      quit               — Abandon the proof
    """)
    pause()

    # Simple exercise
    clear()
    title_bar("Chapter 4: Quick Quiz")
    print("""
  Given these premises:
    Line 1:  p       (Premise)
    Line 2:  q       (Premise)

  You want to derive Kpq. What would you type?
    """)

    result = _quiz(
        "Type your answer (e.g., 'Kpq Ki 1 2')",
        "Kpq Ki 1 2",
        "Ki combines the formulas on lines 1 and 2 into Kpq.",
        flexible=True,
        accept=["Kpq Ki 1 2", "kpq ki 1 2"]
    )
    if result == "quit": return "quit"


# ── Chapter 5: Inference Rules ───────────────────────────────────────────────

def _chapter5():
    clear()
    title_bar("Chapter 5: Inference Rules Overview")
    print("""
  Here are all the inference rules, introduced progressively:

  ┌─────────────────────────────────────────────────────────┐
  │ Games  3-5:  R   Ki  Ko                                 │
  │ Games  6-8:  + Co  (Modus Ponens)                       │
  │ Games  9-11: + Ci  (Conditional Proof)                  │
  │ Games 12-14: + Ai Ao  (Disjunction)                     │
  │ Games 15-17: + No Ni  (Negation)                        │
  │ Games 18-21: + Ei Eo  (Equivalence)                     │
  └─────────────────────────────────────────────────────────┘

  You don't need to memorize them all now.
  Each game level introduces new rules gradually.
  Type "help" during any game to see what's available.
    """)
    pause()

    # R (Reiteration)
    clear()
    title_bar("Rule: R (Reiteration)")
    print("""
  Reiteration is the simplest rule:
    From a line with formula φ, write φ again.

  Why would you want to copy a line?
    It's useful in sub-proofs when you need to bring
    a formula from outside into the current scope.

  Usage:  φ  R  n
    where n is the line number you're copying.

  Example:
    1  p       Premise
    2  p       R 1          ← just a copy of line 1
    """)
    pause()

    # Ki & Ko
    clear()
    title_bar("Rules: Ki & Ko (Conjunction)")
    print("""
  Ki (Conjunction In) — combine two formulas:
    From φ on line m and ψ on line n, write Kφψ.
    Usage:  Kφψ  Ki  m  n

  Ko (Conjunction Out) — split a conjunction:
    From Kφψ on line n, write φ or ψ.
    Usage:  φ  Ko  n    OR    ψ  Ko  n

  Example:
    1  p       Premise
    2  q       Premise
    3  Kpq     Ki 1 2       ← combine p and q
    4  p       Ko 3         ← extract left part of Kpq
    """)
    pause()

    # Co
    clear()
    title_bar("Rule: Co (Modus Ponens)")
    print("""
  Co (Conditional Out / Modus Ponens):
    From Cφψ (if φ then ψ) and φ, conclude ψ.
    Usage:  ψ  Co  m  n
    where one of m,n is Cφψ and the other is φ.

  This is THE fundamental rule of logical reasoning:
    "If it's raining, then the ground is wet."
    "It IS raining."
    "Therefore, the ground is wet."

  Example:
    1  Cpq     Premise       ← if p then q
    2  p       Premise       ← p is true
    3  q       Co 1 2        ← therefore q
    """)
    pause()

    clear()
    title_bar("Tutorial Complete!")
    print("""
  You now know enough to play Games 1-8!

  Quick reference:
    • Game 1 — Speed: identify WFFs
    • Game 2 — Speed: build WFFs from cubes
    • Games 3-5 — Proofs with R, Ki, Ko
    • Games 6-8 — Add Modus Ponens (Co)

  As you advance, new rules will be introduced.
  Type "help" during any game to see available rules.

  Good luck and have fun!
    """)
    pause()


# ── Quiz helper ──────────────────────────────────────────────────────────────

def _quiz(prompt_text, correct, explanation, flexible=False, accept=None):
    """
    Ask a quiz question. Returns "quit" if user types quit.
    If flexible=True, check if the answer contains the correct answer.
    """
    while True:
        answer = ask(prompt_text).strip()
        if answer.lower() == "quit":
            return "quit"
        if answer.lower() == "skip":
            warn("Skipped.")
            return "skip"
        if accept and answer in accept:
            ok("Correct!")
            return "ok"
        if flexible and correct.lower() in answer.lower():
            ok("Correct!")
            return "ok"
        if answer.lower() == correct.lower():
            ok("Correct!")
            return "ok"
        err(f"Not quite. {explanation}")
        info("Try again, or type 'skip' to move on.")
