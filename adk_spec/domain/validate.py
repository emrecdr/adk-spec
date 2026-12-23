"""The structural validator: what code can say of a spec, a delta, a task list and a brief without judging them.

Every rule has one code and one severity, in `SEVERITY`. An ERROR stops work. A WARNING shows, and stops work only
under `--strict`. Whether a requirement is clear, or covered by a task, is not decided here: that is the model's
`check` stage until a measurement moves it.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence

from .brief_md import MARKER_BUDGET, asks, malformed, marker_lines
from .ids import REQ_ID, capability_of, slug_problem
from .model import Brief, Change, Delta, Finding, Removal, Requirement, Severity, Spec, TaskGroup, updated
from .spec_md import fingerprint, render_requirement

#: The code of a file whose text was not read, one that would not open or is no UTF-8: no command writes over it.
#: Found by the code review: a task list not read was taken for one with no box ticked, and drafted again.
UNREAD = "file.unreadable"

#: Every rule's severity. The owner's to set: which faults stop work, and which only show.
SEVERITY: dict[str, Severity] = {
    "syntax": "ERROR",
    "constitution.long": "WARNING",
    "spec.folder-mismatch": "ERROR",
    # Notes, never a failure: a requirement none of whose kept evidence is in the code, and an evidence line that
    # does not read. Raised once real use measures how often a refactor sets the first off (the owner, 2026-11-24).
    "spec.evidence-gone": "INFO",
    # A pull request's CI run (the owner's decision on the audit of 23 December): a verified requirement whose evidence
    # is in a file the pull request changes, for a reviewer to check; and a base the run cannot read to tell.
    "spec.evidence-touched": "INFO",
    "ci.base-unread": "INFO",
    "spec.evidence-unreadable": "INFO",
    "spec.folder-bad-name": "ERROR",
    "spec.id-capability": "ERROR",
    "spec.id-duplicate": "ERROR",
    "spec.id-retired-reused": "ERROR",
    "spec.no-scenario": "ERROR",
    "spec.statement-empty": "ERROR",
    "spec.no-shall": "WARNING",
    "spec.scenario-no-when-then": "WARNING",
    "spec.statement-long": "WARNING",
    "spec.purpose-empty": "WARNING",
    "delta.living-unreadable": "ERROR",
    "delta.empty": "ERROR",
    "delta.added-exists": "ERROR",
    "delta.target-missing": "ERROR",
    "delta.duplicate-op": "ERROR",
    "delta.purpose-missing": "ERROR",
    "delta.purpose-on-existing": "ERROR",
    "delta.base-stale": "ERROR",
    "delta.base-missing": "INFO",
    "delta.drops-scenario": "WARNING",
    "delta.modified-unchanged": "WARNING",
    "delta.removed-no-reason": "WARNING",
    "tasks.id-duplicate": "ERROR",
    "tasks.bad-requirement-id": "ERROR",
    "tasks.no-verify": "WARNING",
    "brief.section-empty": "ERROR",
    "brief.capability-bad-slug": "ERROR",
    "brief.markers-over-budget": "ERROR",
    "brief.marker-malformed": "ERROR",
    "brief.marker-unresolved": "WARNING",
    "delta.marker": "WARNING",
    "tasks.marker": "WARNING",
    "change.unreadable": "ERROR",
    "change.unread": "WARNING",
    "spec.unread": "WARNING",
    "config.invalid": "ERROR",
    UNREAD: "ERROR",
    "change.missing-brief": "ERROR",
    "change.no-deltas": "ERROR",
    "change.missing-tasks": "WARNING",
    "change.missing-design": "WARNING",
    # A merge gate's, made by `validate` alone and never among a change's own findings, which `approve` weighs: an
    # approval its files no longer match, work changed since it was verified, and work that could not be compared.
    "change.approval-void": "WARNING",
    "change.work-drifted": "WARNING",
    "change.drift-unknown": "INFO",
    "check.requirement-no-task": "ERROR",
    "check.task-unknown-requirement": "ERROR",
}
STATEMENT_MAX = 500
_OBLIGES = re.compile(r"\b(SHALL|MUST)\b")


def finding(code: str, message: str, *, path: str | None = None, line: int | None = None) -> Finding:
    """A finding of `code`, at the severity the table gives it."""
    return Finding(severity=SEVERITY[code], code=code, message=message, path=path, line=line)


def failed(findings: Iterable[Finding], *, strict: bool = False) -> bool:
    """Whether `findings` stop work: any ERROR, and under `strict` any WARNING too."""
    stops = {"ERROR", "WARNING"} if strict else {"ERROR"}
    return any(found.severity in stops for found in findings)


def _of_requirement(req: Requirement, capability: str) -> list[Finding]:
    """What one requirement block shows, in a spec or in a delta."""
    found = []
    number = req.id.removeprefix(f"REQ-{capability.upper()}-")
    if number != req.id and number.isdecimal() and capability_of(req.id) is None:
        # Found by the audit of 23 December: the capability is right and the number short, as `REQ-AUTH-1`. No ID is
        # named for it: the one padded with zeros may be another's, or retired (the code review of phase 45).
        found.append(
            finding(
                "spec.id-capability",
                f"{req.id}: a requirement's number has three digits or more, as REQ-{capability.upper()}-<NNN>, one "
                f"no requirement of `{capability}` holds or held.",
            )
        )
    elif capability_of(req.id) != capability:
        found.append(
            finding(
                "spec.id-capability",
                f"{req.id} does not carry the capability `{capability}`. Name it REQ-{capability.upper()}-<NNN>.",
            )
        )
    if not req.scenarios:
        found.append(finding("spec.no-scenario", f"{req.id} has no scenario. Add one `#### Scenario:` at least."))
    if not req.statement:
        found.append(
            finding("spec.statement-empty", f"{req.id} has no statement. Say what the system SHALL or MUST do.")
        )
    elif not _OBLIGES.search(req.statement):
        found.append(finding("spec.no-shall", f"{req.id} states no obligation. Write it with SHALL or MUST."))
    if len(req.statement) > STATEMENT_MAX:
        found.append(
            finding(
                "spec.statement-long",
                f"{req.id}'s statement is longer than {STATEMENT_MAX} characters. Split it, or move detail to a "
                "scenario.",
            )
        )
    for scenario in req.scenarios:
        words = {step.split(" ", 1)[0] for step in scenario.steps}
        if not {"WHEN", "THEN"} <= words:
            found.append(
                finding(
                    "spec.scenario-no-when-then",
                    f"{req.id}'s scenario `{scenario.name}` lacks a WHEN step or a THEN step. Give it both.",
                )
            )
    return found


def validate_spec(spec: Spec) -> list[Finding]:
    """What a living spec shows."""
    found = []
    if not spec.purpose:
        found.append(finding("spec.purpose-empty", f"The spec of `{spec.capability}` has no purpose. Write one."))
    retired = {gone.id for gone in spec.retired}
    for req_id, times in Counter(req.id for req in spec.requirements).items():
        if times > 1:
            found.append(
                finding("spec.id-duplicate", f"{req_id} names {times} requirements. Give each its own number.")
            )
    for req in spec.requirements:
        found += _of_requirement(req, spec.capability)
        if req.id in retired:
            found.append(
                finding(
                    "spec.id-retired-reused",
                    f"{req.id} is listed as retired, and a number is never used twice. Give the requirement a new one.",
                )
            )
    return found


def validate_delta(delta: Delta, living: Spec | None, bases: Mapping[str, str], change: str = "<id>") -> list[Finding]:
    """What a delta shows against the living spec it changes, `None` where the change creates the capability, and
    against the fingerprints recorded when it was based."""
    found = []
    targets = [*delta.modified, *delta.removed]
    if not delta.added and not targets:
        found.append(
            finding(
                "delta.empty",
                f"The delta of `{delta.capability}` holds no operation. Add a requirement under ADDED, MODIFIED or "
                "REMOVED, or delete the file.",
            )
        )
    for req_id, times in Counter(held.id for held in (*delta.added, *targets)).items():
        if times > 1:
            found.append(
                finding("delta.duplicate-op", f"{req_id} stands under {times} operations. Keep it under one, once.")
            )
    for req in (*delta.added, *delta.modified):
        found += _of_requirement(req, delta.capability)
    held = {req.id: req for req in living.requirements} if living else {}
    retired = {gone.id: gone.change for gone in living.retired} if living else {}
    taken = {*held, *retired}
    found += _of_purpose(delta, living)
    found += [
        finding(
            "delta.added-exists",
            f"{req.id} is already in the spec of `{delta.capability}`, or retired there. Give the new requirement "
            "the next free number.",
        )
        for req in delta.added
        if req.id in taken
    ]
    for target in targets:
        found += _of_target(target, held, retired, bases, delta.capability, change)
    found += [
        finding(
            "delta.drops-scenario",
            f"The modified {req.id} drops the scenario `{scenario.name}`. Keep it, or confirm it is meant to go.",
        )
        for req in delta.modified
        if req.id in held
        for scenario in held[req.id].scenarios
        if scenario.name not in {kept.name for kept in req.scenarios}
    ]
    found += [
        finding(
            "delta.modified-unchanged",
            f"{req.id} stands under MODIFIED and says what the spec says already. Take it out, or change it.",
        )
        for req in delta.modified
        if req.id in held and fingerprint(req) == fingerprint(held[req.id])
    ]
    found += [
        finding("delta.removed-no-reason", f"{gone.id} is removed with no reason. Add a `Reason:` line.")
        for gone in delta.removed
        if not gone.reason
    ]
    return found + _marked(delta)


#: What a marker outside the brief is told: an open point there is asked of no one, and holds nothing.
_MARKED = (
    "holds a [NEEDS CLARIFICATION] marker, which only the brief's open points are asked. Write it as decided, on "
    "what the brief says or what you assume; where it names the marker's syntax, quote it as code."
)


def _marked(delta: Delta) -> list[Finding]:
    """The purpose of a delta, each of its requirements and each removal's reason that holds an open point's marker.
    A removal's name is the living spec's, copied, and none of the delta's (phase 36, from Spec Kit, whose spec
    template puts markers in requirements: one in a delta reached the living spec at archive; its code review: one a
    person wrote passed every check, and the drafting gate raised on a reason read alone; and an outside audit of
    636b166: a new capability's purpose was not read)."""
    found = (
        [finding("delta.marker", f"The purpose of `{delta.capability}` {_MARKED}")] if asks(delta.purpose or "") else []
    )
    found += [
        finding("delta.marker", f"{req.id} {_MARKED}")
        for req in (*delta.added, *delta.modified)
        if asks(render_requirement(req))
    ]
    return found + [
        finding("delta.marker", f"The reason {gone.id} is removed {_MARKED}")
        for gone in delta.removed
        if asks(gone.reason)
    ]


def _of_purpose(delta: Delta, living: Spec | None) -> list[Finding]:
    """A delta carries a purpose where it creates its capability, and there alone."""
    if living is None and not delta.purpose:
        return [
            finding(
                "delta.purpose-missing",
                f"`{delta.capability}` is a new capability, and its delta has no purpose. Add a `## Purpose` section.",
            )
        ]
    if living is not None and delta.purpose is not None:
        return [
            finding(
                "delta.purpose-on-existing",
                f"`{delta.capability}` exists, and a delta does not change a purpose. Remove the `## Purpose` section.",
            )
        ]
    return []


def _of_target(
    target: Requirement | Removal,
    held: Mapping[str, Requirement],
    retired: Mapping[str, str],
    bases: Mapping[str, str],
    capability: str,
    change: str,
) -> list[Finding]:
    """What a modified or removed ID shows: it must be in the living spec, and unchanged there since it was based.
    One another change retired is said so: its number is never given again, so ADDED cannot take it back, and a
    removal of it is done already (the code review of phase 36: it was told to add it back)."""
    req_id = target.id
    if req_id in retired:
        by = f"{req_id} was removed from `{capability}` by `{retired[req_id]}`"
        said = (
            f"{by} already. Take it out of this delta."
            if isinstance(target, Removal)
            else f"{by}. Take it out of this delta; to keep it, add its behaviour under ADDED as a new requirement."
        )
        return [finding("delta.target-missing", said)]
    if req_id not in held:
        return [
            finding(
                "delta.target-missing",
                f"{req_id} is not in the living spec of `{capability}`. Change an ID the spec holds, or add it under "
                "ADDED.",
            )
        ]
    if req_id not in bases:
        return [
            finding(
                "delta.base-missing",
                f"No base is recorded for {req_id}: `adk-spec approve {change}` records what the delta was written "
                "against.",
            )
        ]
    if bases[req_id] != fingerprint(held[req_id]):
        return [
            finding(
                "delta.base-stale",
                f"{req_id} changed in the living spec after this delta was based on it. Read the current "
                f"requirement, update the delta, then run `adk-spec rebase {change}`.",
            )
        ]
    return []


def validate_tasks(groups: Sequence[TaskGroup]) -> list[Finding]:
    """What a task list shows."""
    tasks = [task for group in groups for task in group.tasks]
    found = [
        finding("tasks.id-duplicate", f"{task_id} names {times} tasks. Give each its own number.")
        for task_id, times in Counter(task.id for task in tasks).items()
        if times > 1
    ]
    found += [
        finding(
            "tasks.bad-requirement-id",
            f"{task.id} names `{named}`, which is no requirement ID. Write it as REQ-<CAPABILITY>-<NNN>.",
        )
        for task in tasks
        for named in task.requirements
        if not REQ_ID.fullmatch(named)
    ]
    found += [
        finding("tasks.no-verify", f"{task.id} has no `verify` line. Say how its result is checked.")
        for task in tasks
        if task.verify is None
    ]
    found += [finding("tasks.marker", f"The group `{group.title}` {_MARKED}") for group in groups if asks(group.title)]
    return found + [
        finding("tasks.marker", f"{task.id} {_MARKED}")
        for task in tasks
        if asks("\n".join((task.description, *task.files, task.verify or "")))
    ]


#: How to fill a section of a brief whose form is not plain prose: found by the audit of 23 December, `new` writes
#: `Capabilities` empty, and "Fill it in" said nothing of the one form its grammar takes.
_FILL = {
    "Capabilities": "Name each capability it changes, one a line, as `- auth`: a folder under `.spec/specs/`, or a new"
    " one."
}


def validate_brief(brief: Brief, raw: str, *, skip_specs: bool = False) -> list[Finding]:
    """What a brief shows. `raw` is its text, where the clarification markers are counted. A change that says it
    changes no spec (`skip_specs`) names no capability (an outside audit of 1805963)."""
    needed = {"Why": brief.why, "What changes": brief.what_changes, "Capabilities": skip_specs or brief.capabilities}
    found = [
        finding("brief.section-empty", f"The brief's `{name}` section is empty. {_FILL.get(name, 'Fill it in.')}")
        for name, held in needed.items()
        if not held
    ]
    found += [
        finding("brief.capability-bad-slug", f"The brief names a capability that cannot be one: {why}.")
        for capability in brief.capabilities
        if (why := slug_problem(capability))
    ]
    if malformed(raw):
        found.append(
            finding(
                "brief.marker-malformed",
                "The brief begins a `[NEEDS CLARIFICATION` marker that is none: it is not closed with `]` before the "
                "next one begins, or it has no `:` before its question. Write it as "
                "`[NEEDS CLARIFICATION: the question]`, or remove it.",
            )
        )
    open_points = marker_lines(raw)
    if len(open_points) > MARKER_BUDGET:
        found.append(
            finding(
                "brief.markers-over-budget",
                f"The brief holds {len(open_points)} clarification markers, past the {MARKER_BUDGET} it may. The "
                "request is not ready: settle some with its author first.",
            )
        )
    found += [  # each at its line: found by the audit of 23 December, three printed as one with no place
        finding(
            "brief.marker-unresolved", f"The brief leaves a point open: {marker}. Settle it, then remove it.", line=at
        )
        for at, marker in open_points
    ]
    return found


def validate_change(change: Change, living: Mapping[str, Spec]) -> list[Finding]:
    """What a change shows, each finding with the file it is about, relative to the change's folder."""
    found: list[Finding] = []

    def about(path: str, findings: Iterable[Finding]) -> None:
        found.extend(updated(held, path=path) for held in findings)

    if change.brief is None:
        about("brief.md", [finding("change.missing-brief", "The change has no brief.md. Write its brief first.")])
    else:
        about("brief.md", validate_brief(change.brief, change.brief_raw or "", skip_specs=change.state.skip_specs))
    if not change.deltas and not change.state.skip_specs:
        no_delta = "The change holds no delta. Add specs/<capability>/spec.md, or set skip_specs where no spec changes."
        about("specs", [finding("change.no-deltas", no_delta)])
    for capability, delta in sorted(change.deltas.items()):
        found_in = validate_delta(delta, living.get(capability), change.state.bases, change.state.id)
        about(f"specs/{capability}/spec.md", found_in)
    # `plan` drafts for a draft alone: found by the code review, an approved change was sent to a `plan` that refused.
    plan = f"`adk-spec plan {change.state.id}` drafts" if change.state.status == "draft" else ""
    groups = change.tasks or ()
    if not any(group.tasks for group in groups):
        no_tasks = f"The change has no task: {f'{plan} them' if plan else 'write them in tasks.md'}."
        about("tasks.md", [finding("change.missing-tasks", no_tasks)])
    else:
        about("tasks.md", validate_tasks(groups))
    if change.state.needs_design and change.design is None:
        owed = f"The change owes a design and has none: {f'{plan} it' if plan else 'write design.md'}."
        about("design.md", [finding("change.missing-design", owed)])
    return found
