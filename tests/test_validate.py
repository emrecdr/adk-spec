"""The structural validator: each rule of its table fires on its fault, with the table's severity, and on no other."""

from __future__ import annotations

from collections.abc import Callable

import pytest
from samples import BRIEF, DELTA, SPEC, TASKS

from adk_spec.domain.brief_md import parse_brief
from adk_spec.domain.delta_md import parse_delta
from adk_spec.domain.model import Change, ChangeState, Finding, Spec
from adk_spec.domain.spec_md import fingerprint, parse_spec
from adk_spec.domain.tasks_md import parse_tasks
from adk_spec.domain.validate import SEVERITY, failed, validate_change, validate_spec

BASES = {r.id: fingerprint(r) for r in parse_spec(SPEC).requirements}
SCENARIO_ONE = (
    "#### Scenario: Valid credentials\n\n- WHEN the user submits a valid email and password\n"
    "- THEN the system starts a session\n\n"
)
ADDED_BLOCK = DELTA.split("## ADDED Requirements\n\n")[1].split("\n## MODIFIED")[0]
SEARCH = "# Delta: search\n\n## ADDED Requirements\n\n" + ADDED_BLOCK.replace("AUTH", "SEARCH")


def valid() -> tuple[Change, dict[str, Spec]]:
    living = {"auth": parse_spec(SPEC)}
    state = ChangeState(id="passkeys", tier="lean", bases=BASES)
    change = Change(
        state=state,
        brief=parse_brief(BRIEF),
        brief_raw=BRIEF,
        deltas={"auth": parse_delta(DELTA)},
        tasks=parse_tasks(TASKS),
    )
    return change, living


def _change(
    *,
    brief: str = BRIEF,
    delta: str = DELTA,
    tasks: str = TASKS,
    bases: dict[str, str] | None = None,
    skip_specs: bool = False,
    drop: tuple[str, ...] = (),
    needs_design: bool = False,
    status: str = "draft",
) -> list[Finding]:
    """The findings of the valid change with one of its files, its bases or a flag replaced, or a file dropped."""
    parsed = parse_delta(delta)
    held = BASES if bases is None else bases
    state = ChangeState(
        id="passkeys", tier="lean", bases=held, skip_specs=skip_specs, needs_design=needs_design, status=status
    )
    change = Change(
        state=state,
        brief=None if "brief" in drop else parse_brief(brief),
        brief_raw=None if "brief" in drop else brief,
        deltas={} if "deltas" in drop else {parsed.capability: parsed},
        tasks=None if "tasks" in drop else parse_tasks(tasks),
    )
    return validate_change(change, {"auth": parse_spec(SPEC)})


def _spec(text: str) -> list[Finding]:
    return validate_spec(parse_spec(text))


def test_the_valid_change_and_the_valid_spec_have_no_findings() -> None:
    change, living = valid()
    assert validate_change(change, living) == [] and validate_spec(living["auth"]) == []


#: One case a code: the valid input changed in exactly the way the rule's row says.
CASES: dict[str, Callable[[], list[Finding]]] = {
    "spec.id-capability": lambda: _spec(SPEC.replace("REQ-AUTH-001", "REQ-BILLING-001")),
    "spec.id-duplicate": lambda: _spec(SPEC.replace("REQ-AUTH-002", "REQ-AUTH-001")),
    "spec.id-retired-reused": lambda: _spec(SPEC.replace("REQ-AUTH-002", "REQ-AUTH-003")),
    "spec.no-scenario": lambda: _spec(SPEC.replace(SCENARIO_ONE, "")),
    "spec.statement-empty": lambda: _spec(
        SPEC.replace("The system SHALL let a registered user sign in with email and password.\n\n", "")
    ),
    "spec.no-shall": lambda: _spec(SPEC.replace("The system SHALL let", "The system lets")),
    "spec.scenario-no-when-then": lambda: _spec(SPEC.replace("- THEN the system starts a session\n", "")),
    "spec.statement-long": lambda: _spec(SPEC.replace("email and password.", "email and password. " + "x" * 500)),
    "spec.purpose-empty": lambda: _spec(SPEC.replace("Sign-in and session handling.\n\n", "")),
    "delta.empty": lambda: _change(delta="# Delta: auth\n"),
    "delta.added-exists": lambda: _change(delta=DELTA.replace("REQ-AUTH-004", "REQ-AUTH-003")),
    "delta.target-missing": lambda: _change(delta=DELTA.replace("### REQ-AUTH-002", "### REQ-AUTH-009")),
    "delta.duplicate-op": lambda: _change(delta=DELTA.replace("REQ-AUTH-004", "REQ-AUTH-002")),
    "delta.purpose-missing": lambda: _change(delta=SEARCH),
    "delta.purpose-on-existing": lambda: _change(
        delta=DELTA.replace("# Delta: auth\n", "# Delta: auth\n\n## Purpose\n\nAnother purpose.\n")
    ),
    "delta.base-stale": lambda: _change(bases={**BASES, "REQ-AUTH-002": "sha256:" + "0" * 64}),
    "delta.base-missing": lambda: _change(bases={}),
    "delta.drops-scenario": lambda: _change(delta=DELTA.replace("Scenario: Too many failures", "Scenario: Third")),
    "delta.modified-unchanged": lambda: _change(
        delta="# Delta: auth\n\n## MODIFIED Requirements\n\n"
        + SPEC[SPEC.index("### REQ-AUTH-002") : SPEC.index("## Retired")]
    ),
    "delta.removed-no-reason": lambda: _change(
        delta=DELTA.replace("Reason: Passwords are retired in favour of passkeys.\n", "")
    ),
    "tasks.id-duplicate": lambda: _change(tasks=TASKS.replace("T002", "T001")),
    "tasks.bad-requirement-id": lambda: _change(tasks=TASKS.replace("[REQ-AUTH-004] Write", "[FR-004] Write")),
    "tasks.no-verify": lambda: _change(tasks=TASKS.replace("  - verify: read the page\n", "")),
    "tasks.marker": lambda: _change(
        tasks=TASKS.replace("page copy\n", "page copy [NEEDS CLARIFICATION: which words?]\n")
    ),
    "delta.marker": lambda: _change(
        delta=DELTA.replace("with a passkey.\n", "with a passkey. [NEEDS CLARIFICATION: which browsers?]\n", 1)
    ),
    "brief.section-empty": lambda: _change(
        brief=BRIEF.replace("Passwords are the top source of account takeovers.\n\n", "")
    ),
    "brief.capability-bad-slug": lambda: _change(brief=BRIEF.replace("- auth", "- Auth Service")),
    "brief.markers-over-budget": lambda: _change(brief=BRIEF + "[NEEDS CLARIFICATION] " * 4 + "\n"),
    "brief.marker-unresolved": lambda: _change(brief=BRIEF + "[NEEDS CLARIFICATION: which browsers?]\n"),
    "brief.marker-malformed": lambda: _change(brief=BRIEF + "[NEEDS CLARIFICATION: which browsers\n"),
    "change.missing-brief": lambda: _change(drop=("brief",)),
    "change.no-deltas": lambda: _change(drop=("deltas",)),
    "change.missing-tasks": lambda: _change(drop=("tasks",)),
    "change.missing-design": lambda: _change(needs_design=True),
}


def test_a_marker_in_a_purpose_a_groups_title_or_malformed_is_found_too() -> None:
    """An outside audit of 636b166: a new capability's purpose, a group's title and a marker written with no colon
    passed every check and the approval, and the first reached the living spec's purpose at archive."""
    from adk_spec.domain.validate import validate_delta, validate_tasks

    marker = "[NEEDS CLARIFICATION: include SSO?]"
    new = parse_delta(SEARCH.replace("# Delta: search\n", f"# Delta: search\n\n## Purpose\n\nSearch. {marker}\n"))
    assert [f.code for f in validate_delta(new, None, {})] == ["delta.marker"]
    titled = parse_tasks(TASKS.replace("## 1. Passkey sign-in", f"## 1. Passkey sign-in {marker}"))
    assert [f.code for f in validate_tasks(titled)] == ["tasks.marker"]
    filed = parse_tasks(TASKS.replace("  - files: tests/test_passkey.py\n", f"  - files: {marker}\n"))
    assert [f.code for f in validate_tasks(filed)] == ["tasks.marker"], "its cleanup review: a task's files too"
    unclosed = DELTA.replace("with a passkey.\n", "with a passkey. [NEEDS CLARIFICATION which browsers?]\n", 1)
    assert "delta.marker" in {f.code for f in _change(delta=unclosed)}


def test_a_marker_quoted_in_an_indented_code_block_asks_nothing() -> None:
    """Phase 37's code review: four spaces after a blank line make a code block, which quotes the syntax as a code
    span does; a line indented as much that goes on with a paragraph is the paragraph's, and its marker asks."""
    block = DELTA.replace("with a passkey.\n", "with a passkey.\n\n    [NEEDS CLARIFICATION how?]\n", 1)
    assert "delta.marker" not in {f.code for f in _change(delta=block)}
    going_on = DELTA.replace("with a passkey.\n", "with a passkey.\n    [NEEDS CLARIFICATION: which?]\n", 1)
    assert "delta.marker" in {f.code for f in _change(delta=going_on)}


def test_a_marker_in_a_list_items_own_paragraph_asks() -> None:
    """The code review of the deep cleanup since phase 36's: four spaces after a blank line under a list item go on
    with the item, as CommonMark reads them, and the marker reached the living spec; four past its text quote."""
    item = "with a passkey.\n\n- on a phone\n\n    [NEEDS CLARIFICATION: which browsers?]\n"
    listed = DELTA.replace("with a passkey.\n", item, 1)
    assert "delta.marker" in {f.code for f in _change(delta=listed)}
    quoted = listed.replace("    [NEEDS", "      [NEEDS")
    assert "delta.marker" not in {f.code for f in _change(delta=quoted)}


def test_a_target_another_change_retired_names_that_change_and_the_way_out() -> None:
    """Phase 36, from OpenSpec: the refusal said "add it under ADDED", which `delta.added-exists` then refused, as a
    retired number is never given again."""
    modified = DELTA.replace("### REQ-AUTH-002: Lock after failures", "### REQ-AUTH-003: Remember me")
    [said] = [held.message for held in _change(delta=modified) if held.code == "delta.target-missing"]
    assert (
        "removed from `auth` by `drop-remember-me`" in said
        and "add its behaviour under ADDED as a new requirement" in said
    )
    # Found by the code review of phase 36: a removal of it was told to add it back, though it is gone already.
    removed = DELTA.replace("### REQ-AUTH-001: Sign in with email", "### REQ-AUTH-003: Remember me")
    [said] = [held.message for held in _change(delta=removed) if held.code == "delta.target-missing"]
    assert "by `drop-remember-me` already. Take it out of this delta." in said and "ADDED" not in said
    [other] = [held.message for held in CASES["delta.target-missing"]() if held.code == "delta.target-missing"]
    assert "removed by" not in other


@pytest.mark.parametrize("code", sorted(CASES))
def test_each_rule_fires_on_its_fault_with_its_severity(code: str) -> None:
    found = [f for f in CASES[code]() if f.code == code]
    assert found and all(f.severity == SEVERITY[code] for f in found), code
    assert all(len(f.message) > 20 for f in found), "a message says what is wrong and what to change"


def test_every_code_has_a_case_and_a_severity() -> None:
    assert set(CASES) == set(SEVERITY) - {
        "check.requirement-no-task",  # the two of `domain/check.py`, whose cases are in test_check.py
        "check.task-unknown-requirement",
        "syntax",
        "constitution.long",
        "spec.folder-mismatch",
        "spec.folder-bad-name",
        "delta.living-unreadable",
        "change.unreadable",  # the command's, of a change whose state does not read: its case is in test_cli.py
        "change.unread",  # the workspace's, with spec.unread and config.invalid: their cases are in test_cli.py
        "spec.unread",
        "config.invalid",
        "file.unreadable",  # the loader's, of a file that would not open: its cases are in test_cli and test_revise
        "spec.evidence-gone",  # of the evidence kept beside a living spec: its cases are in test_evidence.py
        "spec.evidence-unreadable",
        "change.approval-void",  # a merge gate's, made by `validate` alone: its cases are in test_merge_gate.py
        "change.work-drifted",
        "change.drift-unknown",
        "spec.evidence-touched",  # a pull request's run, made by `validate` alone: its cases are in test_evidence.py
        "ci.base-unread",  # and test_cli.py
    }


@pytest.mark.parametrize(
    ("code", "alone"),
    [("spec.no-shall", True), ("delta.base-stale", True), ("tasks.no-verify", True), ("brief.marker-unresolved", True)],
)
def test_one_fault_raises_its_own_rule_and_no_other(code: str, alone: bool) -> None:
    assert ({f.code for f in CASES[code]()} == {code}) is alone


def test_a_changes_findings_name_the_file_they_are_about() -> None:
    assert {f.path for f in _change(bases={})} == {"specs/auth/spec.md"}
    assert {f.path for f in CASES["tasks.no-verify"]()} == {"tasks.md"}
    assert {f.path for f in CASES["brief.marker-unresolved"]()} == {"brief.md"}


def test_a_change_that_says_it_changes_no_spec_needs_no_delta() -> None:
    assert _change(drop=("deltas",), skip_specs=True) == []


def test_a_change_that_says_it_changes_no_spec_needs_no_capability_in_its_brief() -> None:
    """An outside audit of 1805963: such a brief was refused for an empty `Capabilities` section, a change of no
    spec naming none."""
    bare = BRIEF.replace("## Capabilities\n\n- auth\n", "## Capabilities\n\n")
    assert _change(brief=bare, drop=("deltas",), skip_specs=True) == []
    assert [one.code for one in _change(brief=bare)] == ["brief.section-empty"]


def test_warnings_fail_only_under_strict() -> None:
    warning = Finding(severity="WARNING", code="spec.no-shall", message="m")
    assert failed([warning]) is False and failed([warning], strict=True) is True
    assert failed([Finding(severity="ERROR", code="spec.no-scenario", message="m")]) is True
    assert failed([]) is False


def test_a_task_list_that_holds_no_task_is_no_plan() -> None:
    """Found by review: a tasks.md holding its title alone met the gate that asks for a plan."""
    assert "change.missing-tasks" in {f.code for f in _change(tasks="# Tasks\n")}
    assert "change.missing-tasks" in {f.code for f in _change(tasks="# Tasks\n\n## 1. Nothing yet\n")}


def test_a_requirement_with_no_statement_is_an_error_and_not_also_a_missing_obligation() -> None:
    """Deferred by the review: a requirement holding a header and scenarios alone was only a warning."""
    found = CASES["spec.statement-empty"]()
    assert [(f.code, f.severity) for f in found] == [("spec.statement-empty", "ERROR")]


def test_a_missing_task_list_or_design_names_the_command_that_drafts_it() -> None:
    """Found by the fourth audit: "Plan its tasks in tasks.md" read as "write them by hand", and the design's
    sentence named `adk-spec plan` with no change."""
    (tasks,) = [found.message for found in _change(drop=("tasks",)) if found.code == "change.missing-tasks"]
    (design,) = [found.message for found in _change(needs_design=True) if found.code == "change.missing-design"]
    for said in (tasks, design):
        assert "`adk-spec plan passkeys` drafts" in said, said


def test_an_approved_change_missing_its_tasks_is_told_to_write_them_not_to_plan() -> None:
    """Found by the code review: `plan` drafts no task for an approved change, and the sentence named it."""
    (said,) = [f.message for f in _change(drop=("tasks",), status="approved") if f.code == "change.missing-tasks"]
    assert "adk-spec plan" not in said and "tasks.md" in said


def test_a_bases_step_names_the_change_it_is_for() -> None:
    """Found by an outside audit: the sentences named `rebase` and `approve` with no change, which both need."""
    (stale,) = [
        f.message for f in _change(bases={"REQ-AUTH-002": "sha256:" + "0" * 64}) if f.code == "delta.base-stale"
    ]
    missing = next(f.message for f in _change(bases={}) if f.code == "delta.base-missing")
    assert "`adk-spec rebase passkeys`" in stale and "`adk-spec approve passkeys`" in missing


def test_an_empty_capabilities_section_says_how_to_name_one() -> None:
    """Found by the audit of 23 December: `new` writes the section empty, its grammar takes `- <slug>` lines alone,
    and the refusal said "Fill it in" with no word of the form."""
    bare = BRIEF.replace("## Capabilities\n\n- auth\n", "## Capabilities\n\n")
    (held,) = _change(brief=bare)
    assert "one a line, as `- auth`" in held.message and "folder" in held.message, held.message


def test_a_requirement_number_too_short_is_named_as_such() -> None:
    """Found by the audit of 23 December: `REQ-AUTH-1` in `auth`'s spec was said not to carry the capability `auth`,
    when the capability is right and the number needs three digits."""
    found = validate_spec(parse_spec(SPEC.replace("REQ-AUTH-001", "REQ-AUTH-1")))
    said = [one.message for one in found if one.code == "spec.id-capability"]
    assert said == [
        "REQ-AUTH-1: a requirement's number has three digits or more, as REQ-AUTH-<NNN>, one no requirement of `auth` "
        "holds or held."
    ], said


def test_each_open_point_names_its_line() -> None:
    """Found by the audit of 23 December: three open points printed as three identical lines with no place."""
    from adk_spec.domain.brief_md import parse_brief
    from adk_spec.domain.validate import validate_brief

    raw = BRIEF.replace("Browsers in scope support WebAuthn.", "[NEEDS CLARIFICATION: Which browsers?]")
    found = [one for one in validate_brief(parse_brief(raw), raw) if one.code == "brief.marker-unresolved"]
    at = raw.splitlines().index("[NEEDS CLARIFICATION: Which browsers?]") + 1
    assert [(one.line, "Which browsers?" in one.message) for one in found] == [(at, True)]
