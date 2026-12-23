# MR1.1 Adding Multi-Turn Chat to Northwind

The course agent already knows how to answer catalog questions, look up orders, and call tools. In the original CLI, each call starts with a fresh message list. If you ask a second question like “What colors does it come in?”, the model has no record of what “it” referred to.

## Follow two turns

1. **You:** “Tell me about the Classic Tee.” The agent sends your question to Claude. If Claude calls the catalog, the agent sends back the tool result and gets an answer.
2. **You:** “What colors does it come in?” The agent sends your new question along with the first question, the tool request and result, and the first answer. Claude can now connect “it” to the Classic Tee.

The change is a small **Conversation** object. The CLI creates one for the chat and passes it to every call to the existing agent. A new chat starts with an empty history. [Agent loop](src/apparel_agent/agent/llm_agent.py) · [CLI](src/apparel_agent/main.py)

## Run it

With an Anthropic API key configured, run this from the project directory in PowerShell:

```powershell
$env:PYTHONPATH = 'src'
python -m apparel_agent.main --interactive
```

Enter `/exit` when done. The interactive path calls Claude so it can use conversation history. The original single-turn entry points still support transcript fixtures. History lasts for the current chat.

## Check what was carried forward

The regression test uses a fake model client and inspects the second request. It checks that earlier messages and tool results reach the model in order and that a fresh conversation starts empty. This tests the conversation wiring without a live API call. [Multi-turn test](tests/test_multiturn.py)
