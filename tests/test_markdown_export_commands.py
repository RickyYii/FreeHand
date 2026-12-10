"""A command of several lines (a heredoc) is shown once in the Markdown export, and its output is only its output."""
from __future__ import annotations

from markdown_it import MarkdownIt

from fakes import FakeResponses, call, say
from freehand import session
from freehand.runtime.agent import Agent


def test_markdown_export_does_not_repeat_a_multiline_command_as_its_output(tmp_path):
    command = "cat <<'EOF'\nfrom-the-heredoc\nEOF"
    srv = FakeResponses([[call("bash", 1, command=command)], [say("done")]])
    try:
        session.save_setting("api_base", srv.url)
        d = session.create(tmp_path, interactive=True)
        agent = Agent(d)
        agent.start()
        agent.submit("print something")
    finally:
        srv.close()
    fences = [t.content for t in MarkdownIt().parse(session.export_markdown(d)) if t.type == "fence"]
    assert len(fences) == 1
    lines = fences[0].splitlines()
    assert lines[:3] == ["$ cat <<'EOF'", "from-the-heredoc", "EOF"]
    assert lines[3:-1] == ["from-the-heredoc"]                  # the output, not the command's later lines again
    assert lines[-1].startswith("[exit 0, ")
