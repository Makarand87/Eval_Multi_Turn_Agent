from types import SimpleNamespace
from unittest.mock import Mock

from apparel_agent.agent.llm_agent import Conversation, LLMAgent
from apparel_agent.tools.tool_registry import ToolSpec


def response(*blocks):
    return SimpleNamespace(content=list(blocks))


def reply(text):
    return response(SimpleNamespace(type="text", text=text))


def test_followup_keeps_tool_history_and_uses_live_path():
    client = Mock()
    client.create_message.side_effect = [
        response(SimpleNamespace(type="tool_use", name="catalog", input={}, id="tool-1")),
        reply("I found the Classic Tee."),
        reply("It comes in white."),
        reply("Which product?"),
    ]
    tool = ToolSpec("catalog", "Read catalog", {"type": "object"}, lambda: {"color": "white"})
    agent = LLMAgent({"catalog": tool}, client=client)
    agent.fixture_agent.run_if_fixture = Mock()
    chat = Conversation()

    agent.run("Tell me about the Classic Tee.", conversation=chat)
    followup = agent.run("What colors does it come in?", conversation=chat)
    messages = client.create_message.call_args.kwargs["messages"]
    assert messages[:5] == [
        {"role": "user", "content": "Tell me about the Classic Tee."},
        {"role": "assistant", "content": [{"type": "tool_use", "id": "tool-1", "name": "catalog", "input": {}}]},
        {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "tool-1", "content": '{"color":"white"}'}]},
        {"role": "assistant", "content": [{"type": "text", "text": "I found the Classic Tee."}]},
        {"role": "user", "content": "What colors does it come in?"},
    ]
    assert followup.final_answer == "It comes in white."
    assert followup.tool_calls == []
    agent.fixture_agent.run_if_fixture.assert_not_called()

    agent.run("What colors does it come in?", conversation=Conversation())
    messages = client.create_message.call_args.kwargs["messages"]
    assert messages[0] == {"role": "user", "content": "What colors does it come in?"}
    assert len(messages) == 2
