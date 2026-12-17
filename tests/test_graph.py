"""The code graph beside the reading: built from what a reading may show, ranked by codegraph's search for what
adk-spec asks, and only ever a hint or a lead a stage confirms by reading (the owner, 27 November 2026: never the
only source of truth)."""

from __future__ import annotations

import os

import pytest
from codegraph import build, store
from codegraph.store import path_of
from codegraph_rag.repository import indexed
from conftest import ROOT, _git, repository

from adk_spec.domain.model import Statement
from adk_spec.domain.text import lines_of
from adk_spec.workspace.graph import _asked, built, ranked, ranked_text, reach_text, undefined
from adk_spec.workspace.source import Source

KEY = "-----BEGIN RSA " + "PRIVATE KEY-----\nMIIEowIBAAKCAQEA7x1yQ9\n"
FILES = {
    "app/__init__.py": "",
    "app/engine.py": "class Engine:\n    def start(self):\n        return 1\n",
    "app/cli.py": "from app.engine import Engine\n\ndef main():\n    return Engine().start()\n",
    "app/web.py": "from app.engine import Engine\n",
    "app/store.py": "def save(record):\n    return record\n",
    "tests/test_engine.py": "from app.engine import Engine\n\ndef test_the_engine_starts_the_run(): pass\n",
}


def test_the_graph_holds_only_what_a_reading_may_show(tmp_path) -> None:
    """A key's file is listed unread, with why, and never read (codegraph 0.2.6's `unread`): left out, as before, its
    importers vanished, an import of it read as another package's, and the graph's "at least" did not count it."""
    keys = f'KEY = """\n{KEY}"""\n\ndef secret(): pass\n'
    files = {**FILES, "app/keys.py": keys, "app/use.py": "from app.keys import secret\n", "docs/a.md": "# A\n"}
    repository(tmp_path, files)
    graph = Source.of(tmp_path, exclude=()).graph()
    names = {symbol.id for symbol in graph.symbols}
    assert "app/engine.py::Engine.start" in names and not any(one.startswith("app/keys.py") for one in names)
    assert {file.path for file in graph.files} == set(files) - {"docs/a.md"}, "a document is no part of it"
    (unread,) = graph.unparsed()
    assert unread.path == "app/keys.py" and "private key" in unread.why
    assert graph.importers("app/keys.py") == ("app/use.py",)


def test_files_are_ranked_for_a_request_by_the_names_they_define_with_tests_left_out() -> None:
    found = ranked(indexed(FILES, commit="c"), "Start the engine on every run")
    assert found[0] == ("app/engine.py", "defines `Engine.start`, `Engine`")
    assert all(not path.startswith("tests/") for path, _reason in found)
    assert "app/store.py" not in dict(found), "a file that shares no word and imports nothing near is not ranked"


def test_a_file_whose_docstring_says_the_requests_words_is_ranked_though_no_name_does() -> None:
    """codegraph 0.5.2's search reads a file's comments and docstrings beside its names: measured on adk-spec's history,
    it ranked an answer file first far more often than names alone (docs/measurements/2026-12-16-codegraph-050.md)."""
    files = {
        "app/billing.py": '"""Charge a customer\'s card when an order ships."""\n\ndef run():\n    pass\n',
        "app/other.py": "def helper():\n    pass\n",
    }
    assert ranked(indexed(files, commit="c"), "Charge the card when the order ships") == [
        ("app/billing.py", "mentions card, charge, order, ships")
    ]


def test_a_file_that_takes_a_definition_through_a_re_export_is_ranked_with_why() -> None:
    """codegraph's session (amb #893): a file taking a seed's definition through a package's re-export has the
    package's `__init__.py` as its import's target, and was said to be "imported by 0 files"; codegraph's search names
    the words it holds."""
    files = {
        "pkg/__init__.py": "from .core import Engine\n",
        "pkg/core.py": "class Engine:\n    def start(self):\n        pass\n",
        "app/run.py": "from pkg import Engine\n\ndef main():\n    Engine().start()\n",
    }
    assert dict(ranked(indexed(files, commit="c"), "Start the Engine"))["app/run.py"] == "mentions engine, start"


def test_template_words_in_capitals_are_left_out_of_what_the_search_is_asked() -> None:
    """Round 1 of phase 43's review: SHALL, MUST and a title's "Add" reached the search, which lowered-case removal
    missed; adk-spec's old ranking read every word in lower case first."""
    files = {
        "app/git.py": "def grep_search(term, timeout):\n    pass\n",
        "app/rules.py": '"""A requirement must follow; it shall say why."""\n\ndef check():\n    pass\n',
        "app/adder.py": "def add_item():\n    pass\n",
    }
    asked = "# Add a timeout to grep\n\nThe search SHALL time out. It MUST log it."
    found = ranked(indexed(files, commit="c"), asked)
    assert [path for path, _why in found] == ["app/git.py"]


def test_code_a_request_spells_keeps_its_template_words() -> None:
    """Round 1 of phase 43's review: `request.state` and `new.py` lost their first part, and their exact-name match."""
    assert _asked("Fix `request.state` in `new.py`, request.state, and the make-target") == (
        "Fix `request.state` in `new.py`, request.state, and the make-target"
    )
    assert "delta" not in _asked("# Delta: auth\n\nAdd sign-in").lower(), "adk-spec's own delta heading"


def test_a_match_by_a_dunder_or_a_class_made_inside_a_function_alone_ranks_last_and_names_no_mark() -> None:
    """Round 1 of phase 43's review: "init" ranked every class with an `__init__` above the code it meant, and a
    reason named `other.<locals>.Local`; adk-spec's old ranking left both out."""
    files = {
        "app/cmd_init.py": "def write_profile():\n    pass\n",
        "app/a.py": "class Reader:\n    def __init__(self):\n        pass\n",
        "app/engine.py": "def other():\n    class Local:\n        def launch(self):\n            pass\n\n"
        "    return Local\n",
    }
    held = indexed(files, commit="c")
    assert [path for path, _why in ranked(held, "The init command should list the folders it skipped")] == [
        "app/cmd_init.py",
        "app/a.py",
    ]
    assert ranked(held, "launch the local thing") == [("app/engine.py", "mentions launch, local")]


def test_a_file_reached_only_through_a_test_or_defining_nothing_is_not_ranked() -> None:
    """Round 1 of phase 43's review: a test the answer leaves out still lifted its neighbours, and an empty package's
    `__init__.py` ranked "next to a file the question names"."""
    files = {
        "pkg/__init__.py": "",
        "pkg/sub/__init__.py": "",
        "pkg/sub/auth.py": "def sign_in(user):\n    return user\n",
        "pkg/db.py": "def connect():\n    pass\n",
        "tests/test_auth.py": "from pkg.sub.auth import sign_in\nfrom pkg.db import connect\n\n"
        "def test_a_user_can_sign_in(): pass\n",
    }
    assert ranked(indexed(files, commit="c"), "Let a user sign in.") == [("pkg/sub/auth.py", "defines `sign_in`")]


def test_template_words_at_a_sentences_end_or_after_a_lone_backtick_are_left_out() -> None:
    """Round 2 of phase 43's review: "change." and "request." kept their words, as a dot after a word read as a name's,
    and one unpaired backtick made the rest of the request code."""
    files = {
        "app/git.py": "def grep_search(term, timeout):\n    pass\n",
        "app/change.py": "class Change:\n    request = 1\n",
    }
    held = indexed(files, commit="c")
    asked = "# A grep timeout\n\nLog the grep timeout on every change. Retry the request."
    assert [path for path, _why in ranked(held, asked)] == ["app/git.py"]
    assert "change" not in _asked("Keep the `config file. Every change must add a request id").lower()
    assert _asked("Fix new() and use(x), self.change and path/new") == "Fix new() and use(x), self.change and path/new"


def test_a_file_whose_words_match_ranks_after_the_rest_where_its_only_named_definition_is_a_dunder() -> None:
    """Round 2 of phase 43's review: round 1 dropped such a file, though its docstring matched the request."""
    files = {
        "app/cfg.py": '"""Config holds the header layout."""\n\nclass Cfg:\n    def __init__(self):\n        pass\n',
        "app/header.py": "def header_layout():\n    pass\n",
    }
    assert ranked(indexed(files, commit="c"), "the init of the header layout") == [
        ("app/header.py", "defines `header_layout`"),
        ("app/cfg.py", "mentions header, init, layout"),  # round 3: the words it shares, not a constructor's name
    ]


def test_a_file_that_defines_nothing_is_not_ranked_though_its_import_lines_match() -> None:
    """Round 2 of phase 43's review: a re-exporting `__init__.py` ranked "mentions session, sign" by its import
    lines."""
    files = {
        "pkg/__init__.py": "from .auth import sign_in\nfrom .session import Session\n",
        "pkg/auth.py": "def sign_in(user):\n    return user\n",
        "pkg/session.py": "class Session:\n    pass\n",
    }
    found = ranked(indexed(files, commit="c"), "Let a user sign in with a session")
    assert "pkg/__init__.py" not in dict(found) and {"pkg/auth.py", "pkg/session.py"} <= set(dict(found))


def test_a_requirements_title_in_a_delta_reaches_the_search_without_its_id() -> None:
    """Round 2 of phase 43's review: every line from `##` on was left out, so a requirement's own title never
    counted."""
    said = _asked("# Delta: auth\n\n## ADDED Requirements\n\n### REQ-auth-3: Sign in with a passkey\n")
    assert "passkey" in said and "REQ" not in said and "ADDED" not in said


def test_a_file_next_to_no_match_but_a_left_out_test_is_not_ranked() -> None:
    """Round 3 of phase 43's review: lifted only by a test, a file with another neighbour got that neighbour as its why
    ("imports `pkg/util.py`"), though the request named nothing of either."""
    files = {
        "pkg/__init__.py": "",
        "pkg/util.py": "def pool():\n    pass\n",
        "pkg/sub/__init__.py": "",
        "pkg/sub/auth.py": "def sign_in(user):\n    return user\n",
        "pkg/db.py": "from pkg.util import pool\n\ndef connect():\n    return pool()\n",
        "tests/test_auth.py": "from pkg.sub.auth import sign_in\nfrom pkg.db import connect\n\n"
        "def test_a_user_can_sign_in(): pass\n",
    }
    assert ranked(indexed(files, commit="c"), "Let a user sign in.") == [("pkg/sub/auth.py", "defines `sign_in`")]


def test_a_package_init_that_defines_only_dunders_is_not_ranked_by_its_import_lines() -> None:
    """Round 3 of phase 43's review: an `__all__` made a re-exporting `__init__.py` count as defining."""
    files = {
        "pkg/__init__.py": "from .auth import sign_in\nfrom .session import Session\n\n"
        '__all__ = ["sign_in", "Session"]\n',
        "pkg/auth.py": "def sign_in(user):\n    return user\n",
        "pkg/session.py": "class Session:\n    pass\n",
    }
    assert "pkg/__init__.py" not in dict(ranked(indexed(files, commit="c"), "Let a user sign in with a session"))


def test_a_stray_backtick_does_not_make_the_sentences_after_it_code() -> None:
    """Round 3 of phase 43's review: with three backticks, the sentence between the first two was kept as code."""
    said = _asked("Keep the `config file. Every change must add a request id. Fix `request.state`.")
    assert "change" not in said.lower() and "request.state" in said


def test_a_request_no_name_shares_a_word_with_ranks_nothing() -> None:
    assert ranked(indexed(FILES, commit="c"), "Write the release notes") == []


def test_with_no_request_the_most_imported_files_come_first() -> None:
    """What `init`'s reading is shown: the hubs, a hint for the profile the model checks."""
    found = ranked(indexed(FILES, commit="c"), "")
    assert found == [("app/engine.py", "imported by 2 files")]
    assert ranked_text(found) == "- app/engine.py: imported by 2 files"


def test_the_reach_names_who_takes_a_definition_through_a_re_export_and_its_tests() -> None:
    """codegraph's `users` (amb #740, #749, #755): `from pkg import Engine`, Engine defined in pkg/core.py, uses
    pkg/core.py, and the plan's reach named neither the caller nor its test."""
    files = {
        "pkg/__init__.py": "from .core import Engine\n",
        "pkg/core.py": "class Engine:\n    pass\n",
        "app/cli.py": "from pkg import Engine\n",
        "tests/test_cli.py": "from pkg import Engine\n",
    }
    said = reach_text(build(files, commit="c"), ["pkg/core.py"])
    assert said == "- pkg/core.py: imported by app/cli.py, pkg/__init__.py; tested by tests/test_cli.py"


def test_the_reach_names_who_imports_and_the_tests_that_import_the_files_a_reading_found() -> None:
    """A test matched by its name alone is not named: a task's check would rest on the graph alone."""
    files = {**FILES, "tests/test_store.py": "def test_save(): pass\n"}
    said = reach_text(build(files, commit="c"), ["app/engine.py", "app/store.py", "gone.py"])
    assert said == "- app/engine.py: imported by app/cli.py, app/web.py; tested by tests/test_engine.py"


def test_a_member_its_class_defines_nowhere_is_a_lead_and_no_other_name_is() -> None:
    """Only `Class.member`, where the class is this repository's: any other backticked name (an attribute, a parameter,
    a file) read as defined nowhere (the code review of phase 29). A member a base class defines is defined."""
    files = {**FILES, "app/fast.py": "from app.engine import Engine\n\nclass Fast(Engine):\n    pass\n"}
    note = (
        "`Engine.start` begins it and `Engine.stop` ends it; `Fast.start` is inherited; `self._here`, `change_id`, "
        "`pyproject.toml`, `LlmAgent.run` and `json.loads` are no class's member here"
    )
    statements = [
        Statement(kind="exists", path="app/cli.py", line=1, quote="x", note=note),
        Statement(kind="risk", path="app/cli.py", line=1, quote="x", note="`Engine.gone` may break"),
    ]
    assert undefined(build(files, commit="c"), statements, _lines_of(files)) == [(1, "Engine.stop")]


LOCAL_CLASSES = {
    "app/client.py": "def status(response):\n    return response.status_code\n",
    "app/engine.py": "class Engine:\n    def start(self):\n        return 1\n\n\ndef other():\n    class Local:\n"
    "        def start(self):\n            return 2\n\n    return Local\n",
    "tests/test_client.py": "def test_a_response_is_read():\n    class Response:\n        ok = True\n\n"
    "    assert Response.ok\n",
}


def test_a_class_made_inside_a_function_is_no_class_a_statement_names() -> None:
    """codegraph 0.5.0 lists a class made inside a function, `test_x.<locals>.Response`: filed by its bare name, a
    test's fake `Response` made a library's `Response.status_code` a member defined nowhere (round 1 of phase 42's
    review)."""
    note = "`Response.status_code` is read"
    statements = [Statement(kind="exists", path="app/client.py", line=2, quote="x", note=note)]
    assert undefined(build(LOCAL_CLASSES, commit="c"), statements, _lines_of(LOCAL_CLASSES)) == []


def test_codegraphs_mark_for_a_class_made_inside_a_function_ranks_nothing() -> None:
    """The `<locals>` in such a class's name is codegraph's mark, no word of the code: a request saying "locals"
    ranked every file holding one, its reason naming the mark (round 1 of phase 42's review)."""
    found = ranked(indexed(LOCAL_CLASSES, commit="c"), "Read the locals of the engine")
    assert not any("<locals>" in reason for _path, reason in found)


def test_a_definition_named_by_its_bare_name_is_the_files_own_not_a_local_classs(tmp_path) -> None:
    """`app/engine.py::start` reads `Engine.start`, as before codegraph 0.5.0 listed a local class's `start` beside it
    and the whole file was read (round 1 of phase 42's review)."""
    repository(tmp_path, LOCAL_CLASSES)
    assert Source.of(tmp_path, exclude=())._defined("app/engine.py::start") == ("app/engine.py", 2, 3)


def test_a_member_set_in_a_method_or_taken_from_a_base_outside_is_no_lead() -> None:
    """An outside audit of 1805963: on adk-spec itself 8 of 11 real members were named as defined nowhere. The graph
    holds no attribute set in a method (`self.root = root`), and a base outside the repository (pydantic's
    `BaseModel`) may define any member; a name the class's own lines hold is defined. `object` is every class's base,
    and defines no member a note names."""
    files = {
        "app/model.py": "from pydantic import BaseModel\n\nclass Record(BaseModel):\n    name: str\n",
        "app/reader.py": "class Reader(object):\n    def __init__(self, root):\n        self.root = root\n",
        "app/plain.py": "class Plain:\n    pass\n",
    }
    note = "`Record.model_dump`, `Record.name`, `Reader.root`, `Reader.close` and `Plain.root`"
    statements = [Statement(kind="exists", path="app/reader.py", line=1, quote="x", note=note)]
    assert undefined(build(files, commit="c"), statements, _lines_of(files)) == [(1, "Reader.close"), (1, "Plain.root")]


def test_a_base_made_otherwise_is_open_and_one_python_has_is_asked() -> None:
    """The code review of phase 31: a base the repository makes some other way than a class (SQLAlchemy's
    `Base = declarative_base()`) was followed as a class and named its members defined nowhere; any outside base but
    `object` hid every lead, though Python can list what `Exception` or `ABC` holds; and a name anywhere in the class
    (a docstring, `self.handle.close()`) passed for one the class sets."""
    files = {
        "app/base.py": "Base = declarative_base()\n",
        "app/user.py": "from app.base import Base\n\nclass User(Base):\n    pass\n",
        "app/job.py": "from abc import ABC\n\nclass Job(ABC):\n    pass\n\nclass Boom(Exception):\n    pass\n",
        "app/reader.py": (
            'class Reader:\n    """Never call stop."""\n\n    def __init__(self, handle):\n'
            "        self.handle = handle\n\n    def end(self):\n        self.handle.close()\n"
        ),
    }
    note = "`User.query`, `Job.run`, `Boom.code`, `Boom.args`, `Reader.handle`, `Reader.close` and `Reader.stop`"
    statements = [Statement(kind="exists", path="app/reader.py", line=1, quote="x", note=note)]
    found = undefined(build(files, commit="c"), statements, _lines_of(files))
    assert found == [(1, "Job.run"), (1, "Boom.code"), (1, "Reader.close"), (1, "Reader.stop")]


def test_what_every_class_has_or_a_decorator_makes_names_no_lead() -> None:
    """codegraph's `lookup` never answers `object`'s members, nor what a class decorator makes (`@dataclass`'s
    `__init__`, `__match_args__`): asked of Python, not the graph. Phase 33's code review: any other dunder a class
    lacks, `__enter__`, is a lead, as `with` would fail."""
    files = {"app/plain.py": "from dataclasses import dataclass\n\n@dataclass\nclass Plain:\n    x: int\n"}
    note = "`Plain.__init__`, `Plain.__eq__`, `Plain.__match_args__`, `Plain.x`, `Plain.__enter__` and `Plain.y`"
    # An outside audit of 636b166: what Python gives a dataclass since 3.13 and any class since 3.14, and a file's
    # name, which reads as a member of a class named as the file is; its cleanup review: a file the repository lists,
    # as `json` or `lock` is a member's name too.
    note += ", `Plain.__replace__`, `Plain.__annotations__`, `Plain.__annotate__`, `Plain.toml` and `Plain.json`"
    note += ", `Plain.__static_attributes__`, `Plain.__firstlineno__`, `Plain.__weakref__`"  # its code review
    statements = [Statement(kind="exists", path="app/plain.py", line=1, quote="x", note=note)]
    found = undefined(build(files, commit="c"), statements, _lines_of(files), files=["app/plain.py", "conf/plain.toml"])
    assert found == [(1, "Plain.__enter__"), (1, "Plain.y"), (1, "Plain.json")]


def test_what_codegraph_cannot_see_a_class_set_or_take_is_no_lead() -> None:
    """Phase 33's code review: no graph sees an attribute set in a closure or through `__new__`'s own `self`, so the
    class's own `self.`/`cls.` stays the check after codegraph's; a class with `__getattr__` may have any member. A
    base that is a call (`namedtuple(...)`) is an open base since codegraph 0.2.8, so a member its fields give is no
    lead though the class's lines never set it (adk-review counted 17 such classes in the standard library)."""
    files = {
        "app/point.py": "from collections import namedtuple\n\nclass Point(namedtuple('Point', 'x y')):\n    pass\n",
        "app/conn.py": "class Conn:\n    def open(self):\n        def later():\n            self.sock = 1\n",
        "app/proxy.py": "class Proxy:\n    def __getattr__(self, name):\n        return name\n",
    }
    note = "`Point.x`, `Conn.sock`, `Proxy.fetch` and `Conn.port`"
    statements = [Statement(kind="exists", path="app/conn.py", line=1, quote="x", note=note)]
    assert undefined(build(files, commit="c"), statements, _lines_of(files)) == [(1, "Conn.port")]


def test_a_file_the_reading_withholds_is_never_ranked_to_be_read() -> None:
    """Phase 33's reviews: listed unread, a key's file took import edges and ranked second, and the scout was sent to
    read what the reading refuses."""
    graph = built(
        ["app/engine.py", "app/keys.py"],
        lambda path: (
            "holds a private key" if path == "app/keys.py" else ["from app.keys import KEY", "def start(): pass"]
        ),
        commit="c",
    )
    assert [path for path, _why in ranked(graph, "start the engine")] == ["app/engine.py"]


def test_codegraph_is_pinned_by_commit_where_every_installer_reads_it() -> None:
    """An outside audit of 1805963: a bare `codegraph` in the project's dependencies, with the commit in uv's sources
    alone, which a wheel's metadata drops: `pip install` took PyPI's `codegraph`, another author's. The commit is in
    the dependency itself, the lock holds the same one, and Dependabot leaves it: a bump is a reviewed change. The
    distribution is `codegraph-ast` since 0.4.1, the import name still `codegraph`: uv refuses a requirement that names
    a package otherwise."""
    import re
    import tomllib

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    (named,) = [one for one in project["project"]["dependencies"] if one.startswith("codegraph")]
    pinned = re.fullmatch(r"codegraph-ast @ git\+https://github\.com/emrecdr/codegraph@([0-9a-f]{40})", named)
    assert pinned, named
    assert project["tool"]["hatch"]["metadata"]["allow-direct-references"] is True
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    (locked,) = [one for one in lock["package"] if one["name"] == "codegraph-ast"]
    assert locked["source"]["git"].endswith(f"#{pinned[1]}")
    bot = (ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    assert '- dependency-name: "codegraph-ast"' in bot


def test_a_definition_is_read_by_its_file_and_name_and_an_unknown_one_whole(tmp_path) -> None:
    """The graph finds the lines; where it knows no such definition, the file is read whole: it never refuses a read
    (the code review of phase 29)."""
    repository(tmp_path, FILES)
    got = Source.of(tmp_path, exclude=()).gathered(["app/engine.py::Engine.start"], [], [])
    assert got.read == ("app/engine.py (lines 2 to 3 of 3)",)
    assert "    def start(self):\n        return 1" in got.shown and "class Engine" not in got.shown
    got = Source.of(tmp_path, exclude=()).gathered(["app/engine.py::start"], [], [])
    assert got.read == ("app/engine.py (lines 2 to 3 of 3)",), "one definition of that name in that file: read it"
    got = Source.of(tmp_path, exclude=()).gathered(["app/engine.py::Engine.fly", "gone.py::f"], [], [])
    assert got.read == ("app/engine.py (whole)",) and any(
        "gone.py::f: git lists no such file" in one for one in got.left_out
    )


def test_within_names_the_definition_a_line_stands_in_by_the_files_own_text(tmp_path) -> None:
    """Indentation named the nearest `if`; a person names the function. The code graph named the outer function for a
    closure, and the class for a method under a decorator of several lines (the code review of phase 29)."""
    source = (
        "def decide(user):\n    if user:\n        return password()\n\n"
        "def outer():\n    def inner(x):\n        if x:\n            return x\n    return inner\n\n"
        "class Api:\n    @app.get(\n        '/x',\n    )\n"
        "    def handle(self, x):\n        if x:\n            return x\n"
    )
    repository(tmp_path, {"app/auth.py": source, "notes.txt": "a\n  b\n"})
    held = Source.of(tmp_path, exclude=())
    assert held.within("app/auth.py", 3) == "def decide(user):"
    assert held.within("app/auth.py", 8) == "def inner(x):"
    assert held.within("app/auth.py", 17) == "def handle(self, x):"
    assert held.within("notes.txt", 2) == "a", "no definition: the block it stands in, as before"


def test_a_repository_past_the_cap_gets_no_graph_and_one_graph_serves_a_command(tmp_path, monkeypatch) -> None:
    """Measured by the code review of phase 29: a large tree cost seconds before the first call, and plan built the
    graph twice."""
    from adk_spec.workspace import graph, source

    repository(tmp_path, FILES)
    made = []
    monkeypatch.setattr(graph, "indexed", lambda sources, **held: made.append(len(sources)) or indexed(sources, **held))
    first, second = Source.of(tmp_path, exclude=()), Source.of(tmp_path, exclude=())
    assert first.graph() is second.graph() and made == [len([one for one in FILES if one.endswith(".py")])]
    repository(tmp_path / "big", FILES)
    monkeypatch.setattr(source, "GRAPH_MAX_BYTES", 10)
    assert Source.of(tmp_path / "big", exclude=()).graph().symbols == ()


def test_a_packages_definitions_rank_by_the_packages_name_never_a_dunder_stem() -> None:
    """codegraph 0.2.9 reads a package's definitions by the module's own name, `widgets` for widgets/__init__.py:
    `init`, from the file's stem, matched every `__init__.py` definition to a request saying "init". Phase 35's code
    review: `main` did the same for every `__main__.py`, so a dunder stem is read by its package's name too, as
    codegraph's search reads it since 0.5.3 (round 1 of phase 43's review found it lost on 0.5.2)."""
    files = {
        "widgets/__init__.py": "class Gadget:\n    pass\n",
        "tools/__main__.py": "def run():\n    pass\n",
        "app/db.py": "def connect():\n    pass\n",
    }
    graph = indexed(files, commit="c")
    assert "widgets/__init__.py" not in dict(ranked(graph, "init the database connection"))
    assert "tools/__main__.py" not in dict(ranked(graph, "the main database connection"))
    assert list(dict(ranked(graph, "widgets"))) == ["widgets/__init__.py"], "by the package's name alone"
    assert list(dict(ranked(graph, "tools"))) == ["tools/__main__.py"]


def test_the_requests_own_words_rank_never_the_template_around_them() -> None:
    """Found by the code review of phase 29: "change" and "request" from adk-spec's own headings ranked `Change`
    first for every request."""
    files = {
        "app/git.py": "def grep_search(term, timeout):\n    pass\n",
        "app/change.py": "class Change:\n    request = 1\n",
    }
    found = ranked(
        indexed(files, commit="c"), "# A change is requested\n\n## The request\n\nAdd a timeout to the git grep search"
    )
    assert [path for path, _reason in found] == ["app/git.py"]


def test_a_graph_exactly_a_commits_is_kept_where_every_tool_looks(tmp_path) -> None:
    """The owner: whichever tool builds it, the graph is kept in one place, `.codegraph/` under the project, so each
    tool uses the same one. It is labelled by its commit (agreed with adk-review, amb #721-#736), so only a graph that
    is exactly the commit's is kept: a narrower one, or one of unsaved work, would pass for it (the code review of
    phase 30)."""
    commit = repository(tmp_path, FILES)
    graph = Source.of(tmp_path, exclude=()).graph()
    assert graph.commit == commit and store.load(tmp_path) == graph
    assert _git(tmp_path, "status", "--porcelain") == "", "the folder ignores itself"
    (tmp_path / "app/new.py").write_text("NEW = 1\n", encoding="utf-8")
    assert "app/new.py" in {file.path for file in Source.of(tmp_path, exclude=()).graph().files}
    assert store.load(tmp_path) == graph, "a graph of unsaved work is not kept, and the commit's stands"


SRC_LAYOUT = {
    "pyproject.toml": '[project]\nname = "shop"\nversion = "1"\n\n[build-system]\nrequires = ["hatchling"]\n'
    'build-backend = "hatchling.build"\n',
    "src/shop/__init__.py": "",
    "src/shop/cart.py": "def total(items):\n    return sum(items)\n",
    "tests/test_cart.py": "from shop.cart import total\n\ndef test_a_cart_totals_its_items():\n    assert total([1])\n",
}


def test_a_src_layouts_tests_reach_its_package_through_the_projects_configuration(tmp_path) -> None:
    """codegraph 0.4.0: an absolute import resolves only from the folders a run of its file puts on its path, the
    configuration's among them. Given no configuration, a `src` layout's tests read their own package as outside, and
    the reach named no test of it (measured in docs/measurements/2026-12-16-codegraph-050.md)."""
    repository(tmp_path, SRC_LAYOUT)
    graph = Source.of(tmp_path, exclude=()).graph()
    assert "tests/test_cart.py" in graph.users("src/shop/cart.py", tests=True)


def test_a_graph_whose_configuration_changed_since_the_commit_is_not_kept(tmp_path) -> None:
    """The configuration says how the code runs, so it shapes the graph: a graph built with it edited and unsaved is
    not the commit's, and is not kept."""
    repository(tmp_path, SRC_LAYOUT)
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "shop"\n', encoding="utf-8")
    assert Source.of(tmp_path, exclude=()).graph().commit == "working tree"
    assert not (tmp_path / ".codegraph").exists()


def test_a_file_whose_name_only_ends_as_a_configurations_does_not_stop_a_kept_graph(tmp_path) -> None:
    """codegraph reads `setup.cfg` and the like by their whole name: an untracked `notes_setup.cfg` is none of them,
    and the graph stays the commit's (round 1 of phase 42's review: the names were matched as suffixes)."""
    commit = repository(tmp_path, SRC_LAYOUT)
    (tmp_path / "notes_setup.cfg").write_text("[x]\n", encoding="utf-8")
    graph = Source.of(tmp_path, exclude=()).graph()
    assert graph.commit == commit and store.load(tmp_path) == graph


@pytest.mark.skipif(os.name == "nt", reason="a link needs a privilege on Windows")
def test_a_graph_whose_configuration_could_not_be_read_is_not_kept(tmp_path) -> None:
    """A configuration file the reading will not give (a link here) shapes another tool's graph and not this one, so
    this one is not the commit's (round 1 of phase 42's review: nothing tested it)."""
    (tmp_path / "real.toml").write_text(SRC_LAYOUT["pyproject.toml"], encoding="utf-8")
    (tmp_path / "pyproject.toml").symlink_to("real.toml")
    repository(tmp_path, {path: text for path, text in SRC_LAYOUT.items() if path != "pyproject.toml"})
    assert Source.of(tmp_path, exclude=()).graph().commit == "working tree"
    assert not (tmp_path / ".codegraph").exists()


def test_a_setup_py_holding_a_key_keeps_the_graph_from_being_the_commits(tmp_path) -> None:
    """A `setup.py` is configuration too: withheld for a key, another tool still reads it so, and this graph is not the
    commit's (round 2 of phase 42's review: the docs said any Python file holding a key left it kept)."""
    repository(tmp_path, {**SRC_LAYOUT, "setup.py": f'KEY = """\n{KEY}"""\n'})
    assert Source.of(tmp_path, exclude=()).graph().commit == "working tree"
    assert not (tmp_path / ".codegraph").exists()


def test_a_graph_narrower_than_its_commits_is_not_kept(tmp_path) -> None:
    """A file the person excluded is never listed, so the graph is narrower than the commit's. An outside audit of
    636b166: it was labelled by the commit all the same, which a reader takes for the commit's whole graph."""
    repository(tmp_path, FILES)
    graph = Source.of(tmp_path, exclude=("app/store.py",)).graph()
    assert graph.files and graph.commit == "working tree"
    assert not (tmp_path / ".codegraph").exists()


@pytest.mark.skipif(os.name == "nt", reason="Windows names no file with a colon")
def test_a_definition_in_a_file_whose_name_holds_two_colons_is_read(tmp_path) -> None:
    """An outside audit of 636b166: `path::name` was split at its first `::`, though a name never holds one."""
    repository(tmp_path, {"app/odd::name.py": "def f():\n    return 1\n", "src/lib.rs": "fn parse() {}\n"})
    source = Source.of(tmp_path, exclude=())
    assert source._defined("app/odd::name.py::f") == ("app/odd::name.py", 1, 2)
    # Its code review: a Rust or C++ name holds `::` too, and its file is read whole, as before.
    assert source._defined("src/lib.rs::Parser::parse") == ("src/lib.rs", None, None)


def test_a_graph_with_a_file_unread_for_another_reason_is_not_kept(tmp_path, monkeypatch) -> None:
    """Phase 33's reviews: a file past the reading's cap, a link, one not UTF-8 or a read that failed is adk-spec's
    policy or this machine's state; another tool would read it, so the graph is not the commit's."""
    from adk_spec.workspace import source

    repository(tmp_path, FILES)
    monkeypatch.setattr(source, "FILE_MAX_BYTES", 40)
    assert Source.of(tmp_path, exclude=()).graph().unparsed()
    assert not (tmp_path / ".codegraph").exists()


def test_a_commits_graph_with_a_keys_file_unread_is_kept(tmp_path) -> None:
    """codegraph 0.2.6's `unread`: every file of the commit is in the graph, a key's listed unread with why and never
    read, as a file that does not parse is; adk-spec's own repository, which holds such files, kept none before."""
    commit = repository(tmp_path, {**FILES, "app/keys.py": f'KEY = """\n{KEY}"""\n'})
    graph = Source.of(tmp_path, exclude=()).graph()
    assert graph.commit == commit and store.load(tmp_path) == graph
    assert KEY.split("\n")[1] not in path_of(tmp_path).read_text(encoding="utf-8")


def test_a_graph_that_cannot_be_kept_changes_nothing_and_says_nothing(tmp_path) -> None:
    repository(tmp_path, FILES)
    (tmp_path / ".codegraph").write_bytes(b"mine\n")
    assert Source.of(tmp_path, exclude=()).graph().symbols
    assert (tmp_path / ".codegraph").read_bytes() == b"mine\n"


def test_no_graph_is_kept_past_what_a_graph_is_built_for(tmp_path, monkeypatch) -> None:
    """An empty graph would tell another tool the repository holds no code."""
    repository(tmp_path, FILES)
    monkeypatch.setattr("adk_spec.workspace.source.GRAPH_MAX_BYTES", 10)
    assert not Source.of(tmp_path, exclude=()).graph().files
    assert not (tmp_path / ".codegraph").exists()


def _lines_of(files: dict[str, str]):
    return lambda path: lines_of(files[path])
