"""The living spec's grammar: rendered canonically, parsed strictly, and fingerprinted a requirement at a time."""

from __future__ import annotations

import pytest
from samples import SPEC

from adk_spec.domain.model import GrammarError, Retired, Scenario
from adk_spec.domain.spec_md import fingerprint, parse_spec, render_requirement, render_spec
from adk_spec.domain.text import sha256_of

FENCE = "`" * 3
BOM = chr(0xFEFF)


def test_a_canonical_spec_survives_parse_and_render_unchanged() -> None:
    assert render_spec(parse_spec(SPEC)) == SPEC


def test_parse_reads_ids_names_statements_scenarios_and_the_retired() -> None:
    spec = parse_spec(SPEC)
    assert spec.capability == "auth" and spec.purpose == "Sign-in and session handling."
    assert [(r.id, r.name) for r in spec.requirements] == [
        ("REQ-AUTH-001", "Sign in with email"),
        ("REQ-AUTH-002", "Lock after failures"),
    ]
    assert spec.requirements[0].statement == "The system SHALL let a registered user sign in with email and password."
    steps = ("GIVEN four failed attempts", "WHEN a fifth attempt fails", "THEN the account is locked")
    assert spec.requirements[1].scenarios == (
        Scenario(name="Too many failures", steps=(*steps, "AND the user is told why")),
    )
    assert spec.retired == (Retired(id="REQ-AUTH-003", name="Remember me", change="drop-remember-me"),)


def test_a_hand_edited_spec_renders_to_the_canonical_form() -> None:
    messy = BOM + SPEC.replace("- WHEN", "- **when**").replace("## Purpose\n", "## Purpose\n\n\n").replace("\n", "\r\n")
    assert render_spec(parse_spec(messy)) == SPEC


def test_a_statement_keeps_its_paragraphs() -> None:
    two = SPEC.replace("email and password.", "email and password.\n\nA locked account cannot sign in.")
    assert parse_spec(two).requirements[0].statement.split("\n\n")[1] == "A locked account cannot sign in."
    assert render_spec(parse_spec(two)) == two


@pytest.mark.parametrize(
    ("broken", "line", "said"),
    [
        ("stray text\n" + SPEC, 1, "title"),
        (SPEC.replace("## Requirements", "## Requirments"), 7, "Requirments"),
        (SPEC.replace("### REQ-AUTH-001: Sign in with email", "### Sign in with email"), 9, "REQ-"),
        (SPEC.replace("- WHEN the user", "WHEN the user"), 15, "step"),
        (SPEC.replace("#### Scenario: Too many failures", "#### Notes"), 22, "Notes"),
        (SPEC.replace("- REQ-AUTH-003: Remember me (removed by drop-remember-me)", "- REQ-AUTH-003"), 31, "removed by"),
    ],
)
def test_a_spec_off_the_grammar_is_refused_with_its_line(broken: str, line: int, said: str) -> None:
    with pytest.raises(GrammarError) as caught:
        parse_spec(broken)
    assert caught.value.line == line and said in caught.value.message


def test_a_spec_missing_a_section_is_refused() -> None:
    with pytest.raises(GrammarError) as caught:
        parse_spec("# auth\n\n## Purpose\n\nSign-in.\n")
    assert "## Requirements" in caught.value.message


def test_a_fingerprint_is_of_the_canonical_block_alone() -> None:
    one, two = parse_spec(SPEC).requirements
    assert fingerprint(one) == sha256_of(render_requirement(one)) != fingerprint(two)
    assert fingerprint(parse_spec(SPEC.replace("\n", "\r\n")).requirements[0]) == fingerprint(one)
    other_purpose = SPEC.replace("Sign-in and session handling.", "Another purpose.")
    assert fingerprint(parse_spec(other_purpose).requirements[0]) == fingerprint(one)


@pytest.mark.parametrize(
    ("unclosed", "said"), [(f"{FENCE}\nexample", "3 backticks"), (f"````\nexample\n{FENCE}", "4 backticks")]
)
def test_a_code_fence_that_is_never_closed_is_refused_at_its_opening_line(unclosed: str, said: str) -> None:
    """Found by review: an unclosed fence swallowed every later requirement and the retired list, with no finding.
    A shorter line closes none (phase 36)."""
    with pytest.raises(GrammarError) as caught:
        parse_spec(SPEC.replace("email and password.", f"email and password.\n\n{unclosed}"))
    assert caught.value.line == 13 and "never closed" in caught.value.message and said in caught.value.message


def test_a_fence_written_before_phase_36_is_refused_with_the_rule_it_breaks() -> None:
    """Found by the code review of phase 36: a fence of three round another of three read as closed before, and the
    refusal said only to close it, at the line meant to close it."""
    nested = f"{FENCE}markdown\n{FENCE}python\nx\n{FENCE}\n{FENCE}"
    with pytest.raises(GrammarError) as caught:
        parse_spec(SPEC.replace("email and password.", f"email and password.\n\n{nested}"))
    assert caught.value.line == 17 and "a fence that holds another needs more backticks" in caught.value.message
    assert "indented three spaces at most" in caught.value.message, "phase 37's code review: the indent read since"


def test_a_statement_opening_with_inline_code_keeps_the_next_requirement_its_own() -> None:
    """Phase 36, from OpenSpec a6cd3bc: a line opening with inline code was read as a fence, and two of them took
    the requirement between into the first one's statement, with no finding."""
    first = SPEC.replace("The system SHALL let", f"{FENCE}make{FENCE} builds it. The system SHALL let")
    both = first.replace("The system SHALL lock", f"{FENCE}lock{FENCE} runs. The system SHALL lock")
    spec = parse_spec(both)
    assert [held.id for held in spec.requirements] == ["REQ-AUTH-001", "REQ-AUTH-002"]
    assert spec.requirements[0].statement.startswith(f"{FENCE}make{FENCE} builds it.")
    assert len(parse_spec(first).requirements) == 2


@pytest.mark.parametrize(
    "fenced",
    [
        f"{FENCE}\n### not a heading\n## Retired\n{FENCE}",
        "~~~\n### not a heading\n## Retired\n~~~",
        f"````markdown\n{FENCE}yaml\n### not a heading\n{FENCE}\n## Retired\n````",
        f"{FENCE}markdown\n{FENCE}python\n### not a heading\n{FENCE}",
        f"~~~\n{FENCE}\n### not a heading\n~~~",
        f"  {FENCE}\n### not a heading\n   {FENCE}",
    ],
    ids=[
        "backticks",
        "tildes",
        "a longer fence round a shorter",
        "an info string closes nothing",
        "the other kind",
        "indented up to three spaces",
    ],
)
def test_a_heading_inside_a_code_fence_stays_in_the_statement(fenced: str) -> None:
    """Phase 36 added all but the first: a tilde fence, a longer fence, and a line of the other character or with an
    info string after it, each as CommonMark reads it."""
    spec = parse_spec(SPEC.replace("email and password.", f"email and password.\n\n{fenced}"))
    assert len(spec.requirements) == 2 and "### not a heading" in spec.requirements[0].statement
    assert parse_spec(render_spec(spec)) == spec


def test_a_fence_is_indented_three_spaces_at_most() -> None:
    """An outside audit of 636b166: CommonMark reads a fence indented up to three spaces, in a list say, and a heading
    inside one was read as a requirement of its own. Four spaces make an indented code line, no fence."""
    from adk_spec.domain.spec_md import fenced_lines

    assert fenced_lines([f"   {FENCE}", "### x", f"  {FENCE}  "]) == [True, True, True]
    assert fenced_lines([f"    {FENCE}", "### x"]) == [False, False]


def test_text_before_the_first_section_is_refused_inside_a_fence_too() -> None:
    """Deferred by the review: fenced text between the title and the purpose parsed, and was gone on the next render."""
    with pytest.raises(GrammarError) as caught:
        parse_spec(SPEC.replace("# auth\n", f"# auth\n\n{FENCE}\nkept nowhere\n{FENCE}\n"))
    assert caught.value.line == 3
