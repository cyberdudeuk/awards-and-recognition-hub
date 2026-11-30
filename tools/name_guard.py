"""Approved-names guard: nobody is named on the public Hub unless an official source has named them first.

Why (30 November 2026): publishing used to depend on a private list of names that must never appear
(the NAME_SCAN_LIST secret). A list of banned names protects only against names someone thought of in
advance. This guard turns it round: it lists what is allowed.

  N1  Every public_winners record has a public source: an https link, a date and a known source type.
      Names inside a sourced record (the entry and its description) are public facts and may appear.
  N2  Every other name-like phrase in what the build publishes (two capitalised words side by side,
      such as "Jane Smith" or "Dr Smith") is in data/approved-names.json. That file holds award,
      organisation, place and interface wording only, never a person. A new phrase stops the build
      until a person approves it in a pull request.

The phrases found are not printed unless NAME_GUARD_SHOW=1, so a private name never reaches a public
CI log. Locally: NAME_GUARD_SHOW=1 python build.py

  python -I tools/name_guard.py --selftest
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPROVED = os.path.join(ROOT, "data", "approved-names.json")
SOURCE_TYPES = {"Organiser page", "Official blog", "Trade press", "GOV.UK"}
WORD = r"[A-Z][a-z]+(?:[-'’][A-Za-z]+)?"
PAIR = re.compile(r"(?=\b(" + WORD + r")\s+(" + WORD + r")\b)")


def pairs(text):
    """Every two capitalised words side by side, overlapping ("Jane Mary Smith" gives two)."""
    return {m.group(1) + " " + m.group(2) for m in PAIR.finditer(text or "")}


def approved_phrases(path=APPROVED):
    with open(path, encoding="utf8") as f:
        return set(json.load(f)["phrases"])


def check(text, data, approved=None):
    """Return (unapproved phrases, winner rows without a public source)."""
    approved = approved_phrases() if approved is None else approved
    exempt, unsourced = set(), []
    for i, r in enumerate(data.get("public_winners", [])):
        ok = len(r) >= 10 and str(r[7]).startswith("https://") and bool(r[8]) and r[9] in SOURCE_TYPES
        if ok:
            exempt |= pairs(r[3]) | pairs(r[6])
        else:
            unsourced.append(i)
    return sorted(pairs(text) - approved - exempt), unsourced


def selftest():
    row = ["Some Awards", 2026, "Winner", "Jane Smith", "individual", "Home Office", "Led a review.",
           "https://example.org/winners", "1 Jan 2026", "Organiser page"]
    ok = {"public_winners": [row]}
    assert check("Staff at Home Office won.", ok, {"Home Office"}) == ([], []), "N2 flagged an approved phrase"
    assert check("Winner: Jane Smith.", ok, set()) == ([], []), "N1 did not exempt a sourced winner's name"
    assert "Peter Jones" in check("Met Peter Jones today.", ok, set())[0], "N2 missed a name nobody approved"
    assert "Dr Patel" in check("Ask Dr Patel.", ok, set())[0], "N2 missed a titled name"
    bad = {"public_winners": [row[:7] + ["http://example.org", "1 Jan 2026", "Organiser page"]]}
    names, rows = check("Winner: Jane Smith.", bad, set())
    assert rows == [0] and "Jane Smith" in names, "N1 accepted a record without an https source"
    bad = {"public_winners": [row[:9] + ["A friend"]]}
    assert check("x", bad, set())[1] == [0], "N1 accepted an unknown source type"
    live = approved_phrases()
    assert not [p for p in live if p.split()[0] in {"Mr", "Mrs", "Ms", "Miss", "Sir", "Dame", "Lord", "Lady"}], \
        "the approved list holds a titled person"
    return True


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        print("name_guard selftest: N1 and N2 each fail on their deliberate breaks; approved phrases pass")
