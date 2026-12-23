"""Run the Northwind shopping assistant in a local Gradio chat."""

from contextlib import closing
import logging
import os
from pathlib import Path
import sys

import gradio as gr
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "MR1_Northwind_Apparel_Project" / "src"))

from apparel_agent.agent.llm_agent import Conversation, LLMAgent
from apparel_agent.config import MODEL_NAME
from apparel_agent.data.repository import ApparelRepository
from apparel_agent.tools.policy_tools import POLICY_PROMPT, load_policy_pages, policy_tool_spec
from apparel_agent.tools.tool_registry import build_tool_registry


TITLE = "Northwind Apparel Assistant"
DESCRIPTION = (
    "Find products, check sizes and stock, and ask about Northwind’s return, "
    "exchange, and coupon policies. Follow-up questions stay in this chat. "
    "This demo provides information about store policies and products."
)
EXAMPLES = [
    "Tell me about the Classic Tee.",
    "Is the Classic Tee available in large?",
    "Can I exchange a final-sale item?",
    "Can I use two coupons on the same cart?",
]
READ_TOOLS = ("search_catalog", "get_product_details", "check_inventory")
CHAT_PROMPT = POLICY_PROMPT + """
This chat can answer product, inventory, and general policy questions. For requests to
modify a cart, reserve an item, process a refund, or check a particular order, explain
the limitation and offer the information you can provide.
"""


def build_chat(agent_factory=LLMAgent) -> gr.Blocks:
    """Build the interface with backend conversation history isolated to each chat."""
    policy = policy_tool_spec(load_policy_pages(ROOT / "MR1_policy_handbook.md"))

    def respond(message, history, conversation):
        message = message.strip()
        if not message:
            return "", history, conversation
        try:
            shop = ApparelRepository()
            with closing(shop.connection):
                registry = build_tool_registry(shop)
                tools = {name: registry[name] for name in READ_TOOLS}
                tools[policy.name] = policy
                agent = agent_factory(tools, model_name=MODEL_NAME, temperature=0, system_prompt=CHAT_PROMPT)
                result = agent.run(message, conversation=conversation)
        except Exception:
            logging.exception("Northwind chat request failed")
            raise gr.Error("The assistant could not complete this request. Please try again.") from None

        messages = [
            *history,
            {"role": "user", "content": message},
            {"role": "assistant", "content": result.final_answer},
        ]
        return "", messages, conversation

    with gr.Blocks(title=TITLE) as demo:
        gr.Markdown(f"# {TITLE}\n{DESCRIPTION}")
        chatbot = gr.Chatbot(
            value=[], height=440, label="Conversation",
            placeholder="Ask a shopping question or choose an example below.",
        )
        conversation = gr.State(value=Conversation())
        with gr.Row():
            textbox = gr.Textbox(label="Message", placeholder="Ask about a product or store policy…", scale=8)
            send = gr.Button("Send", variant="primary")
            reset = gr.Button("New chat")

        gr.Examples(examples=EXAMPLES, inputs=textbox, label="Try an example")
        gr.on(
            triggers=[textbox.submit, send.click],
            fn=respond,
            inputs=[textbox, chatbot, conversation],
            outputs=[textbox, chatbot, conversation],
            concurrency_id="northwind-chat",
            trigger_mode="once",
            api_name="chat",
        )
        reset.click(
            lambda: ("", [], Conversation()),
            outputs=[textbox, chatbot, conversation],
            concurrency_id="northwind-chat",
            api_name="new_chat",
        )
    return demo


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    load_dotenv(ROOT.parent / ".env")
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY before starting the Northwind chat.")
    build_chat().launch(server_name="127.0.0.1", theme=gr.themes.Soft(primary_hue="teal"))
