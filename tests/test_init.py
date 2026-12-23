"""`adk-spec init` in an existing repository: the tree made, then the code read by the reading of phases 6 and 7, a
profile of the repository written, and the rules already true of the code drafted into the template constitution."""

from __future__ import annotations

import os

import pytest
from conftest import on_the_fake, repository, run

from adk_spec.domain.secrets import scrub_lines
from adk_spec.orchestration.explore import MAX_CALLS
from adk_spec.workspace.files import read_text, write_text
from adk_spec.workspace.layout import CONSTITUTION_TEXT
from adk_spec.workspace.skill import SKILL_PARTS

SCOUT, SURVEY = "You choose what to read", "You read parts of a repository's code"
REVIEW = "You review what a reading of a repository's code found"
FILES = {
    "src/app.py": "def login(user):\n    return password(user)\n",
    "tests/test_app.py": "def test_login():\n    assert login('a')\n",
}
CONVENTION = {
    "kind": "convention",
    "file": "tests/test_app.py",
    "quote": "def test_login():",
    "note": "Each module has a test in tests/.",
}
PROFILE, RULES = ".spec/profile.md", ".spec/constitution.md"


@pytest.fixture(autouse=True)
def _fake_arm(monkeypatch) -> None:
    on_the_fake(monkeypatch)


def survey(*statements: dict) -> dict:
    return {"statements": list(statements), "more_files": [], "more_folders": [], "more_searches": []}


def reads_the_tests(fake_provider) -> None:
    fake_provider.answers_when(SCOUT, {"files": ["tests/test_app.py"], "folders": [], "searches": [], "reason": "."})
    fake_provider.answers_when(SURVEY, survey(CONVENTION))


def test_init_reads_the_code_writes_the_profile_and_drafts_the_rules(
    tmp_path, capsys, fake_provider, monkeypatch
) -> None:
    from adk_spec.interfaces import cli

    monkeypatch.setattr(cli, "on_path", lambda name, *_: f"/elsewhere/{name}")  # an editor finds it: no PATH hint
    repository(tmp_path, FILES)
    reads_the_tests(fake_provider)
    assert run(tmp_path, "init") == 0
    out = capsys.readouterr().out
    said = [line.split()[0] for line in out.splitlines()]
    # The skill, then the reading; the unset test command said before the next step (U8).
    assert said == ["made", "wrote", "wrote", "reading", "explored", "wrote", "drafted", "tests", "next"], out
    assert "wrote     .spec/profile.md\n" in out
    assert "drafted   1 rule into .spec/constitution.md: keep, edit or delete each\n" in out
    assert read_text(tmp_path / PROFILE).startswith("# This repository\n\nRead from the repository at commit ")
    constitution = read_text(tmp_path / RULES)
    assert constitution.startswith(CONSTITUTION_TEXT.rstrip("\n")) and "\n## Drafted from the code\n" in constitution
    assert "- Each module has a test in tests/. (`tests/test_app.py:1`: `def test_login():`)\n" in constitution


@pytest.mark.usefixtures("fake_provider")
def test_init_says_what_it_will_spend_before_it_reads(tmp_path, capsys) -> None:
    repository(tmp_path, FILES)
    assert run(tmp_path, "init") == 0
    (reading,) = [line for line in capsys.readouterr().out.splitlines() if line.startswith("reading")]
    assert f"up to {MAX_CALLS} model calls" in reading and MAX_CALLS == 7 and "--no-explore skips it" in reading


def test_no_explore_and_no_repository_read_nothing(tmp_path, capsys, fake_provider) -> None:
    repository(tmp_path / "repo", FILES)
    assert run(tmp_path / "repo", "init", "--no-explore") == 0
    (tmp_path / "plain").mkdir()
    assert "init --refresh" in capsys.readouterr().out
    assert run(tmp_path / "plain", "init") == 0
    assert fake_provider.requests == [] and not (tmp_path / "repo" / PROFILE).exists()
    out = capsys.readouterr().out
    assert (tmp_path / "plain/.spec").is_dir() and out.split()[0] == "made"
    assert "refresh" not in out, "outside a repository, a refresh reads nothing either"


def test_no_model_ready_makes_the_tree_and_says_how_to_read_later(tmp_path, capsys, monkeypatch, fake_provider) -> None:
    repository(tmp_path, FILES)
    monkeypatch.delenv("GOOGLE_API_KEY")
    assert run(tmp_path, "init") == 0
    out = capsys.readouterr().out
    assert (tmp_path / ".spec").is_dir() and "not read" in out and "init --refresh" in out
    assert fake_provider.requests == [] and read_text(tmp_path / RULES) == CONSTITUTION_TEXT


def test_refresh_rewrites_the_profile_and_never_the_constitution(tmp_path, fake_provider) -> None:
    repository(tmp_path, FILES)
    reads_the_tests(fake_provider)
    assert run(tmp_path, "init") == 0
    mine = "# Constitution\n\nVersion: 1\n\nEvery change ships with a test.\n"
    write_text(tmp_path / RULES, mine)
    write_text(tmp_path / PROFILE, "# This repository\n\nWritten by hand.\n")
    assert run(tmp_path, "init", "--refresh") == 0
    profile = read_text(tmp_path / PROFILE)
    assert read_text(tmp_path / RULES) == mine and "Written by hand." not in profile and "Each module has a" in profile


def test_refresh_where_there_is_no_workspace_is_refused(tmp_path, capsys, fake_provider) -> None:
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--refresh") == 2
    assert ".spec" in capsys.readouterr().err and not (tmp_path / ".spec").exists() and fake_provider.requests == []


def test_a_reading_that_keeps_nothing_writes_no_profile(tmp_path, capsys, fake_provider) -> None:
    repository(tmp_path, FILES)
    fake_provider.answers_when(SURVEY, survey())
    assert run(tmp_path, "init") == 0
    assert "explored  nothing: " in capsys.readouterr().out
    assert not (tmp_path / PROFILE).exists() and read_text(tmp_path / RULES) == CONSTITUTION_TEXT


def test_a_reading_that_ends_early_writes_a_partial_profile(tmp_path, fake_provider) -> None:
    repository(tmp_path, FILES)
    reads_the_tests(fake_provider)
    fake_provider.answers_when(REVIEW, "not json")
    assert run(tmp_path, "init") == 0
    assert "This reading is partial: review:" in read_text(tmp_path / PROFILE)
    assert read_text(tmp_path / RULES) == CONSTITUTION_TEXT, "no rule from a reading the review did not finish"


def test_a_secret_reaches_neither_the_profile_nor_a_rule(tmp_path, fake_provider) -> None:
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    config = f'AWS_KEY = "{key}"\nTIMEOUT = 30\n'
    repository(tmp_path, {**FILES, "config.py": config})
    shown = scrub_lines(config)[0].split("\n")[0]
    fake_provider.answers_when(SCOUT, {"files": ["config.py"], "folders": [], "searches": [], "reason": "."})
    convention = {"kind": "convention", "file": "config.py", "quote": shown, "note": "Keys are set in config.py."}
    fake_provider.answers_when(SURVEY, survey(convention))
    assert run(tmp_path, "init") == 0
    profile, constitution = read_text(tmp_path / PROFILE), read_text(tmp_path / RULES)
    assert key not in profile and key not in constitution and "[REDACTED" in constitution


def test_a_refresh_that_reads_nothing_says_so_in_its_exit_code(tmp_path, monkeypatch, fake_provider) -> None:
    """A first init never fails: the tree is what it owes. A refresh owes the profile."""
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    fake_provider.answers_when(SURVEY, survey())
    assert run(tmp_path, "init", "--refresh") == 3
    monkeypatch.delenv("GOOGLE_API_KEY")
    assert run(tmp_path, "init", "--refresh") == 2


def test_init_inside_another_workspace_is_refused(tmp_path, capsys, fake_provider) -> None:
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    capsys.readouterr()
    assert run(tmp_path / "src", "init") == 2
    assert "init --refresh" in capsys.readouterr().err and not (tmp_path / "src/.spec").exists()
    assert fake_provider.requests == []


def test_a_refresh_drafts_while_the_constitution_is_still_the_template(tmp_path, fake_provider) -> None:
    """A first init made with no model, or with --no-explore, drafted nothing: the refresh every message points to
    drafts, as long as the constitution is still exactly the template."""
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    reads_the_tests(fake_provider)
    assert run(tmp_path, "init", "--refresh") == 0
    assert "\n## Drafted from the code\n" in read_text(tmp_path / RULES)


def test_refresh_with_no_explore_writes_what_needs_no_model_and_reads_nothing(tmp_path, capsys, fake_provider) -> None:
    """Found by the fourth audit and the skill's code review: a workspace made before the skill could be given it
    only by a reading, which called a model and rewrote the profile."""
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    (tmp_path / SKILL).unlink()
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    said = capsys.readouterr().out
    assert f"wrote     {SKILL}" in said and "reading" not in said and fake_provider.requests == []


def test_init_asks_for_the_whole_repository_and_for_conventions_as_rules(tmp_path, fake_provider) -> None:
    """Measured live: the profile leaned on the newest feature, and most drafted rules were descriptions."""
    from conftest import between

    repository(tmp_path, FILES)
    assert run(tmp_path, "init") == 0
    (scout,) = [
        str(r.config.system_instruction)
        for r in fake_provider.requests
        if str(r.config.system_instruction).startswith(SCOUT)
    ]
    brief = " ".join(between(scout, "brief").split())
    assert "the whole repository, not one feature of it" in brief
    assert "as a rule new code must follow" in brief and "one sentence" in brief


# The Agent Skill: how an assistant uses adk-spec, read by GitHub Copilot and Claude Code from the repository.
SKILL = "/".join(SKILL_PARTS)


def test_init_writes_a_skill_an_assistant_reads_in_the_form_the_standard_asks(tmp_path, capsys) -> None:
    """The owner's choice, 23 November 2026, after the third audit: `init` writes an Agent Skill, which both GitHub
    Copilot and Claude Code read from `.claude/skills/`, so an assistant knows how to use adk-spec with nothing set up.
    The form is agentskills.io's: a name that is its folder's, lowercase and hyphens, and a description of 1,024
    characters at most."""
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    assert f"wrote     {SKILL}" in capsys.readouterr().out
    text = read_text(tmp_path / SKILL)
    head, _, body = text.removeprefix("---\n").partition("\n---\n")
    fields = dict(line.split(": ", 1) for line in head.splitlines())
    assert fields["name"] == SKILL_PARTS[2] == "adk-spec"
    assert 0 < len(fields["description"]) <= 1024
    for said in ("adk-spec status", "--no-input", "tasks.md", "- [x]", "adk-spec approve", "--override"):
        assert said in body, said


def test_a_refresh_keeps_a_skill_a_person_edited_and_says_so(tmp_path, capsys) -> None:
    """The skill is the person's once they edit it: a refresh keeps it, in one line (the audit of 25 November, C3)."""
    assert run(tmp_path, "init", "--no-explore") == 0
    write_text(tmp_path / SKILL, read_text(tmp_path / SKILL) + "Mine.\n")
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert read_text(tmp_path / SKILL).endswith("Mine.\n")
    assert f"kept      {SKILL}: not the text adk-spec wrote" in capsys.readouterr().out


def test_a_refresh_replaces_a_skill_adk_spec_wrote_with_its_text_now(tmp_path, capsys, monkeypatch) -> None:
    """The audit of 25 November (C3): written once, an install never had a better skill. A text adk-spec shipped is
    known by its hash, and replaced; nothing is written into the file to know it by."""
    from adk_spec.domain.text import sha256_of
    from adk_spec.workspace import skill

    older = "---\nname: adk-spec\ndescription: an older text\n---\n"
    monkeypatch.setattr(skill, "SHIPPED", skill.SHIPPED | {sha256_of(older)})
    assert run(tmp_path, "init", "--no-explore") == 0
    write_text(tmp_path / SKILL, older)
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert read_text(tmp_path / SKILL) == skill.SKILL_TEXT and f"replaced  {SKILL}" in capsys.readouterr().out
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert SKILL not in capsys.readouterr().out, "the text it has now is said no more"


def test_every_skill_text_adk_spec_wrote_is_known_by_its_fingerprint() -> None:
    """Change the skill's text and add its fingerprint: every one shipped stays, so a refresh knows each as its own."""
    from adk_spec.domain.text import sha256_of
    from adk_spec.workspace.skill import SHIPPED, SKILL_TEXT

    now = sha256_of(SKILL_TEXT)
    assert now in SHIPPED, f"add {now} to SHIPPED, and keep every other"
    shipped = {  # 18f9839, 83bd317, a22a99c: whole, as a truncated or wrong one would keep every such skill as edited
        "sha256:47e9424dde775d1682a9dbb08b956f3f933c792782f0caada80e61998adde8c9",
        "sha256:ed51f2d572f68659c5618cc99be09ad981ef2c0863dca489a948e22ec9d278f0",
        "sha256:b581cfcb44924462d53add2a3e76ada3efaa4db63aae9dcbf8bba4a6d7ffc33d",
    }
    assert shipped <= SHIPPED


def test_the_skill_says_what_to_run_for_what_the_person_asks() -> None:
    """The audit of 25 November (C1): the skill listed the commands, not which to run for a plain request."""
    from adk_spec.workspace.skill import SKILL_TEXT

    for asked in ('"what is next?"', "a feature, a fix", '"is it done?"', '"implement <id>"'):
        assert asked in SKILL_TEXT, asked


@pytest.mark.parametrize("held", [".claude", ".Claude/"], ids=["a-file", "a-case-twin"])
def test_a_skill_that_cannot_be_written_is_a_line_and_init_ends_well(tmp_path, capsys, held) -> None:
    """Found by the code review: where `.claude` was a file, a link or a folder named but for case, writing the skill
    failed `init` after the tree was made, and every refresh after it failed at the same line, before the profile."""
    repository(tmp_path, FILES)
    if held.endswith("/"):
        (tmp_path / held).mkdir()
    else:
        (tmp_path / held).write_text("mine\n", encoding="utf-8")
    assert run(tmp_path, "init", "--no-explore") == 0
    said = capsys.readouterr().out
    assert f"skipped   {SKILL}: " in said and "next" in said and (tmp_path / ".spec").is_dir()


def test_a_skill_that_is_no_text_is_a_line_and_a_refresh_ends_well(tmp_path, capsys) -> None:
    """Read to be known, a skill saved as UTF-16 is a short line, never a failed refresh."""
    assert run(tmp_path, "init", "--no-explore") == 0
    (tmp_path / SKILL).write_bytes("Mine".encode("utf-16"))
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert f"skipped   {SKILL}: not UTF-8; save it as UTF-8\n" in capsys.readouterr().out


def test_a_first_init_keeps_a_skill_the_repository_has_and_says_so_plainly(tmp_path, capsys) -> None:
    """Found by the code review of phase 23: a skill of the repository's own was said to be edited."""
    repository(tmp_path, FILES)
    write_text(tmp_path / SKILL, "---\nname: adk-spec\ndescription: mine\n---\n\nMine.\n")
    assert run(tmp_path, "init", "--no-explore") == 0
    assert read_text(tmp_path / SKILL).endswith("Mine.\n")
    assert f"kept      {SKILL}: not the text adk-spec wrote" in capsys.readouterr().out


def test_the_skill_is_no_part_of_the_code_a_reading_or_verify_sees(tmp_path) -> None:
    """Found by the code review: written untracked, the skill was listed with the repository's code, so a reading
    could take its rules for the code's own, and `verify` judged it as new work. A skill of the person's still is."""
    from adk_spec.workspace.git import diff, files

    base = repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    write_text(tmp_path / ".claude/skills/release/SKILL.md", "---\nname: release\ndescription: mine\n---\n")
    listed = files(tmp_path, exclude=())
    assert SKILL not in listed and ".claude/skills/release/SKILL.md" in listed
    assert "adk-spec/SKILL.md" not in diff(tmp_path, base, exclude=())


def test_a_refresh_writes_the_skill_where_a_workspace_made_before_it_has_none(tmp_path, capsys, fake_provider) -> None:
    repository(tmp_path, FILES)
    reads_the_tests(fake_provider)
    assert run(tmp_path, "init", "--no-explore") == 0
    (tmp_path / SKILL).unlink()
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh") == 0
    assert (tmp_path / SKILL).is_file() and f"wrote     {SKILL}" in capsys.readouterr().out


def test_init_says_no_test_command_is_set_until_one_is(tmp_path, capsys) -> None:
    """The audit of 25 November (U8): `verify` said so only after the work was done, its verdicts then resting on the
    diff alone."""
    assert run(tmp_path, "init", "--no-explore") == 0
    assert "tests     none named: set [verify] test in .spec/config.toml\n" in capsys.readouterr().out


def test_init_says_nothing_of_the_test_command_once_one_is_set(tmp_path, capsys) -> None:
    """Found by the code review of phase 22: only the unset case was held."""
    assert run(tmp_path, "init", "--no-explore") == 0
    config = tmp_path / ".spec/config.toml"
    config.write_text(config.read_text(encoding="utf-8") + '\n[verify]\ntest = ["pytest"]\n', encoding="utf-8")
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert "tests     none named" not in capsys.readouterr().out


@pytest.mark.parametrize(
    ("broken", "said"),
    [
        (lambda text: text.replace("[project]", "[project]\nbogus = 1").encode(), "holds `bogus` under [project]"),
        (lambda text: text.encode("utf-16"), "is not UTF-8. Save it as UTF-8"),
    ],
    ids=["a key it does not read", "not UTF-8"],
)
def test_init_with_a_config_that_does_not_read_still_ends_with_its_next_step(tmp_path, capsys, broken, said) -> None:
    """Found by the code review of phase 22: asking the config for its test command stopped a refresh at its end.
    And by the cleanup review of phase 36: one not UTF-8 escaped as a `NotTextError`, which the guard let past."""
    assert run(tmp_path, "init", "--no-explore") == 0
    config = tmp_path / ".spec/config.toml"
    config.write_bytes(broken(config.read_text(encoding="utf-8")))
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert "next      " in capsys.readouterr().out
    assert run(tmp_path, "validate") == 1
    assert f"ERROR config.invalid .spec/config.toml  The file {said}" in capsys.readouterr().out


def test_init_shows_the_reading_the_most_imported_files(tmp_path, fake_provider) -> None:
    """With no request to rank for, the hubs: a hint for the profile, which the model checks against what it read."""
    from conftest import between, sent_to

    files = {
        "lib/core.py": "def run():\n    pass\n",
        "lib/a.py": "from lib.core import run\n",
        "lib/b.py": "from lib.core import run\n",
    }
    repository(tmp_path, {**FILES, **files})
    reads_the_tests(fake_provider)
    assert run(tmp_path, "init") == 0
    scout = sent_to(fake_provider, SCOUT)
    assert between(scout, "ranked") == "- lib/core.py: imported by 2 files"
    assert between(sent_to(fake_provider, REVIEW), "leads") == "- Most imported, and not read: lib/core.py"


def test_init_refuses_the_home_folder_and_a_root_that_is_not_there(tmp_path, monkeypatch, capsys) -> None:
    """Phase 36, from OpenSpec ee9038a and 137404b: in the home folder `init` wrote a skill Claude Code loads in every
    project, and each repository below found that workspace; a mistyped root was made, as an empty folder."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    assert run(home, "init", "--no-explore") == 2
    assert "home folder" in capsys.readouterr().err
    assert not (home / ".spec").exists() and not home.joinpath(*SKILL_PARTS).exists()
    assert run(tmp_path / "typo", "init", "--no-explore") == 2
    assert "no folder" in capsys.readouterr().err and not (tmp_path / "typo").exists()
    (home / ".spec").mkdir()  # one made before phase 36: no command below finds it, and none writes there
    (home / "proj").mkdir()
    capsys.readouterr()
    assert run(home / "proj", "init", "--refresh", "--no-explore") == 2
    assert not home.joinpath(*SKILL_PARTS).exists() and not (home / ".mcp.json").exists()
    # Found by the code review of phase 36: the one passed over is named, not taken for no folder at all.
    assert f"{home / '.spec'} is passed over" in capsys.readouterr().err
    (home / ".spec").rmdir()
    other_case = home.parent / home.name.upper()  # the same folder where letter case is not told apart
    assert run(other_case, "init", "--no-explore") == 2
    assert not (home / ".spec").exists() and not home.joinpath(*SKILL_PARTS).exists()


@pytest.mark.skipif(os.name == "nt", reason="a link needs a privilege on Windows that a test run does not hold")
def test_a_copy_linked_to_the_skill_is_refreshed_through_it_and_never_skipped(tmp_path, capsys) -> None:
    """Found by the code review of phase 36: a person who links `.agents/skills` to `.claude/skills`, not copying it,
    was told at every refresh that it was skipped as a link, though it reads the skill now."""
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".agents/skills").symlink_to(tmp_path / ".claude/skills", target_is_directory=True)
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert "skipped" not in capsys.readouterr().out


def test_the_copy_for_antigravity_is_refreshed_never_made_and_no_part_of_the_code(
    tmp_path, capsys, monkeypatch
) -> None:
    """Phase 36, from OpenSpec a0993e9: the README has a person copy the skill to `.agents/skills/` for Antigravity.
    Listed with the code, its rules read as the code's own, and a refresh left it at the text it was copied with."""
    from adk_spec.domain.text import sha256_of
    from adk_spec.workspace import skill
    from adk_spec.workspace.git import files

    copy = "/".join(skill.COPY_PARTS)
    repository(tmp_path, FILES)
    assert run(tmp_path, "init", "--no-explore") == 0
    assert not (tmp_path / copy).exists() and copy not in capsys.readouterr().out
    older = "---\nname: adk-spec\ndescription: an older text\n---\n"
    monkeypatch.setattr(skill, "SHIPPED", skill.SHIPPED | {sha256_of(older)})
    write_text(tmp_path / copy, older)
    write_text(tmp_path / ".agents/skills/release/SKILL.md", "---\nname: release\ndescription: mine\n---\n")
    listed = files(tmp_path, exclude=())
    assert copy not in listed and ".agents/skills/release/SKILL.md" in listed
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert read_text(tmp_path / copy) == skill.SKILL_TEXT and f"replaced  {copy}" in capsys.readouterr().out
    write_text(tmp_path / copy, older + "Mine.\n")
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert f"kept      {copy}: not the text adk-spec wrote" in capsys.readouterr().out


def test_init_below_a_repository_s_top_says_where_the_top_is(tmp_path, capsys) -> None:
    """Found by the audit of 23 December: made in a subfolder, `.spec`, the skill and `.mcp.json` were written there
    and nothing was said, though an editor opened at the repository's top reads neither file."""
    repository(tmp_path)
    below = tmp_path / "pkg" / "sub"
    below.mkdir(parents=True)
    capsys.readouterr()
    assert run(below, "init", "--no-explore") == 0
    out = capsys.readouterr().out
    assert "note      " in out and "is the git repository's top" in out and "reads neither" in out, out


def test_init_with_no_repository_says_what_needs_one(tmp_path, capsys) -> None:
    capsys.readouterr()
    assert run(tmp_path, "init", "--no-explore") == 0
    assert "note      no git repository here: `verify` and the code reading need one" in capsys.readouterr().out


def test_init_at_a_repository_s_top_notes_nothing_and_without_a_reading_names_the_empty_rules(tmp_path, capsys) -> None:
    """With `--no-explore` nothing was drafted: the step names the rules to write, not "keep what is true"."""
    repository(tmp_path)
    capsys.readouterr()
    assert run(tmp_path, "init", "--no-explore") == 0
    out = capsys.readouterr().out
    assert "note      " not in out
    assert "next      write the project's rules in constitution.md" in out, out


def test_the_config_init_writes_shows_every_setting_and_sets_none_but_the_tier(tmp_path) -> None:
    """Found by the audit of 23 December: the template showed none of the settings that keep a file from a model or
    cap the spend, and said the tier was for "a new change", where `propose` sizes each request itself."""
    from adk_spec.workspace.config import Config, load_config

    assert run(tmp_path, "init", "--no-explore") == 0
    path = tmp_path / ".spec/config.toml"
    text = read_text(path)
    for shown in ("# [repository]", "# exclude = ", "# [limits]", "# max_tokens = ", "# keep_runs = ", "# timeout = "):
        assert shown in text, shown
    assert "`adk-spec new` gives without --tier" in text
    held = load_config(path)
    assert (held.max_tokens, held.keep_runs, held.exclude, held.test) == (Config.max_tokens, Config.keep_runs, (), ())


def test_init_through_a_link_finds_the_repository_s_top(tmp_path, capsys) -> None:
    """Found by the code review of phase 45: the top was looked for along the link's own path, so a folder of a
    repository reached through a link read as one with no repository."""
    repository(tmp_path / "repo")
    (tmp_path / "repo" / "sub").mkdir()
    link = tmp_path / "link"
    try:
        link.symlink_to(tmp_path / "repo" / "sub", target_is_directory=True)
    except OSError:  # a Windows account with no right to make a link
        pytest.skip("no symbolic link here")
    capsys.readouterr()
    assert run(link, "init", "--no-explore") == 0
    out = capsys.readouterr().out
    assert "no git repository here" not in out and "is the git repository's top" in out, out


def test_init_whose_reading_drafted_no_rule_names_the_rules_to_write(tmp_path, capsys, monkeypatch) -> None:
    """Found by the code review of phase 45: a reading that could not run left the constitution the template, and
    the step still said to keep what is true of it."""
    repository(tmp_path)
    monkeypatch.setenv("SPEC_PROVIDER", "none-in-a-test")  # no model can be reached: the reading says why, and stops
    capsys.readouterr()
    assert run(tmp_path, "init") == 0
    assert "next      write the project's rules in constitution.md" in capsys.readouterr().out
