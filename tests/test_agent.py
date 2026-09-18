from unittest.mock import Mock

from src.devtools_agent import AutomationRequest, run_automation


def test_diagnostic_blocks_release_after_tool_handoff():
    client = Mock()
    first = Mock()
    first.choices = [Mock(message=Mock(tool_calls=None))]
    client.chat.completions.create.return_value = first
    result = run_automation(
        AutomationRequest(repository="acme/payments", branch="main", release="release", diagnostics=["lint"]),
        client,
    )
    assert result.status == "blocked"
    assert result.summary == "release requires diagnostic fixes"
