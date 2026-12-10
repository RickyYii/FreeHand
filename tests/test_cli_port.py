"""A port outside 0-65535 is refused by the argument parser, not by a traceback from bind()."""
from __future__ import annotations

import pytest

from freehand import cli


@pytest.mark.parametrize("command", [["web", "--no-open"], ["login"]])
@pytest.mark.parametrize("port", ["70000", "-1"])
def test_a_port_out_of_range_is_a_usage_error(command, port, capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main([*command, "--port", port])
    assert exc.value.code == 2
    assert "0-65535" in capsys.readouterr().err


def test_the_ends_of_the_range_are_ports():
    assert (cli.port("0"), cli.port("65535")) == (0, 65535)
