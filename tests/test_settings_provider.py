"""A hand-edited config.json with a provider Freehand does not know stops every command with one line."""
from __future__ import annotations

import pytest

from freehand import cli, session, workbench

BAD = '{"provider": "openai"}\n'                     # `freehand login openai`'s name, not the API's


def write_bad_settings():
    path = session.settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(BAD, encoding="utf-8")
    return path


@pytest.mark.parametrize("argv", [["doctor"], ["models"], ["-p", "hi"]])
def test_unknown_provider_in_config_is_one_line_not_a_traceback(argv, capsys):
    path = write_bad_settings()
    assert cli.main(argv) == 2
    err = capsys.readouterr().err
    assert '"openai"' in err and "openai-responses" in err and str(path) in err
    assert path.read_text(encoding="utf-8") == BAD


def test_the_browser_interface_reports_an_unknown_provider_as_an_invalid_config():
    # Service health shows this and offers to move the file aside; new conversations wait until it is fixed.
    write_bad_settings()
    assert '"openai"' in (workbench.Workbench.config_problem() or "")
