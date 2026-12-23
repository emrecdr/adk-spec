"""A change's brief as Markdown: why, what changes, what does not, which capabilities, the impact, the assumptions.

The grammar: line 1 is `# <title>`; then the six sections of `SECTIONS`, in that order, each `## <name>`. A missing
section parses as empty, for the validator to judge; one the grammar does not name is refused. `Capabilities` is a
list of `- <slug>` lines. A point the author could not settle is marked `[NEEDS CLARIFICATION: <question>]`.
"""

from __future__ import annotations

import re

from .model import Brief, GrammarError
from .spec_md import fenced_lines, fenced_or_none, paragraphs, sections_of, title_of
from .text import flat, lines_of, normalise, plain

SECTIONS = ("Why", "What changes", "Non-goals", "Capabilities", "Impact", "Assumptions")
#: A point left open for a person to settle, with or without its question, which is the pattern's one group.
MARKER = re.compile(r"\[\s*NEEDS\s+CLARIFICATION\s*(?::([^\]]*))?\]", re.IGNORECASE)
#: How every marker begins. One that begins so and is no marker was left unclosed, holds no colon before its
#: question, or stands inside the question of another.
_OPENER = re.compile(r"\[\s*NEEDS\s+CLARIFICATION", re.IGNORECASE)
#: How many markers a brief may hold: past it, the request is not ready to be specified.
MARKER_BUDGET = 3
_TITLE = re.compile(r"# (\S.*)")
_ITEM = re.compile(r"- (\S.*)")
_HEADINGS = tuple(f"## {name}" for name in SECTIONS)
_CAPABILITIES = "## Capabilities"
_FIELDS = {
    "## Why": "why",
    "## What changes": "what_changes",
    "## Non-goals": "non_goals",
    "## Impact": "impact",
    "## Assumptions": "assumptions",
}


def markers(text: str) -> list[str]:
    """Every clarification marker in `text`, in order."""
    return [found[0] for found in MARKER.finditer(text)]


def marker_lines(text: str) -> list[tuple[int, str]]:
    """Every clarification marker in `text`, in order, with the line it opens on, counted from 1."""
    return [(text.count("\n", 0, found.start()) + 1, found[0]) for found in MARKER.finditer(text)]


#: A list item's marker and the spaces after it, where its text starts (CommonMark).
_ITEM_START = re.compile(r" {0,3}(?:[-+*]|\d{1,9}[.)])(?: {1,4}|$)")
#: A code span: a run of backticks, and what stands before the next run of as many on the line.
_CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")


def asks(text: str) -> bool:
    """Whether `text` begins a marker outside code, well formed or not: one written with no colon asks as much (an
    outside audit of 636b166), and one in a code span, a fence or a block indented four spaces after a blank line
    quotes the syntax, and asks nothing (the code review of phase 36: a requirement that names it was sent back on
    every try; and of phase 37). A line indented as much that goes on with a paragraph is the paragraph's, and under
    a list item four spaces past its text make a block, as less go on with the item (a code review, 2026-12-02). A
    fence never closed, mid-edit or in a removal's reason read alone, is read as text with no fence, as
    `changed_ids` does."""
    lines = lines_of(text)
    fenced = fenced_or_none(lines)
    prose, code, blank, item = [], False, True, 0
    for line, held in zip(lines, fenced, strict=True):
        if not line.strip():
            blank = True
            continue
        spaced = line.expandtabs(4)
        indent = len(spaced) - len(spaced.lstrip(" "))
        if blank and indent < item:  # a line after a blank, left of the item's text, ends the item
            item = 0
        code = not held and indent >= item + 4 and (code or blank)
        blank = False
        if not (held or code):
            prose.append(line)
            item = _item_text(spaced, indent, item)
    return _OPENER.search(_CODE_SPAN.sub("", "\n".join(prose))) is not None


def _item_text(spaced: str, indent: int, item: int) -> int:
    """Where the text of the list item `spaced` begins, one inside the item whose text begins at `item` or one beside
    it; `item` where the line begins none."""
    within = item if indent >= item else 0
    found = _ITEM_START.match(spaced, within)
    return found.end() if found else item


def malformed(text: str) -> int:
    """How often `text` begins a marker that is none. Such a line is counted as no open point, or runs on to the
    next `]` and takes what stands between into its question."""
    return len(_OPENER.findall(text)) - len(MARKER.findall(text))


def asked_in(text: str) -> list[str]:
    """The question of each marker in `text`, in order, on one line: nothing for a marker that holds none."""
    return [flat(found[1] or "") for found in MARKER.finditer(text)]


def worded(question: str) -> str:
    """An open point's question as a marker can hold it, and as `asked_in` reads it back: plain text on one line,
    with no bracket in it that would end the marker early."""
    return plain(question).replace("[", "(").replace("]", ")")


def marker_of(question: str) -> str:
    """The marker a brief's file holds for an open point."""
    return f"[NEEDS CLARIFICATION: {worded(question)}]"


def assumption_count(text: str) -> int:
    """How many assumptions a brief's Assumptions section states: its sentences, its open points' markers aside. Found
    live, phase 15: on gpt-4.1 a standard brief assumed where it might have asked, and the owner chose to have
    `propose` say how many there are to check before approving."""
    for marker in markers(text):
        text = text.replace(marker, "")
    lines = [line.strip() for line in text.strip().split("\n") if line.strip()]
    # Found by an outside audit: a list's items without full stops were one, a numbered list counted its numbers as
    # sentences, and "None." was one.
    if len(lines) == 1 and _NO_ASSUMPTION.fullmatch(lines[0]):
        return 0
    if items := [line for line in lines if _LIST_ITEM.match(line)]:
        return len(items)
    return len([one for one in re.split(r"(?<=[.!?])\s+", text.strip()) if one.strip()])


#: A line that says there is no assumption; and one that opens an item of a list, bulleted or numbered.
_NO_ASSUMPTION = re.compile(r"(?i)(?:none|n/?a|no assumptions?)\.?")
_LIST_ITEM = re.compile(r"(?:[-*]|\d+[.)])\s")


def parse_brief(text: str) -> Brief:
    """The brief `text` holds. `GrammarError`, with its line, where the text is off the grammar."""
    lines = lines_of(normalise(text))
    fenced = fenced_lines(lines)
    top, title = title_of(lines, _TITLE, "# <title>")
    found = sections_of(lines, fenced, top, _HEADINGS, "a brief")
    capabilities = []
    for at in range(*found.get(_CAPABILITIES, (0, 0))):
        if not lines[at]:
            continue
        item = _ITEM.fullmatch(lines[at])
        if item is None:
            raise GrammarError(at + 1, "under Capabilities each line names one capability, `- <slug>`")
        capabilities.append(item[1].strip())
    held = {field: paragraphs(lines, fenced, *found.get(heading, (0, 0))) for heading, field in _FIELDS.items()}
    return Brief(title=title, capabilities=tuple(capabilities), **held)


def render_brief(brief: Brief) -> str:
    """The brief in its canonical form: every section, in order."""
    chunks = [f"# {brief.title}"]
    for heading in _HEADINGS:
        chunks.append(heading)
        if heading == _CAPABILITIES:
            body = "\n".join(f"- {capability}" for capability in brief.capabilities)
        else:
            body = getattr(brief, _FIELDS[heading])
        if body:
            chunks.append(body)
    return "\n\n".join(chunks) + "\n"
