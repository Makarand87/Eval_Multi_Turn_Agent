# Evaluating and Improving Agentic Applications

This workspace contains notes, labs, and assignments from the DeepLearning.AI course. The **Northwind Apparel** project extends the course agent with multi-turn chat, policy search, and evaluations that show where a response succeeded or failed.

## What the project does

- **Chat.** The Gradio interface lets you find products, check stock by size, and ask about returns, exchanges, and coupons. Follow-up questions keep their context within each chat.
- **Policy search.** The agent can look up rules in a fictional ten-page handbook and cite the relevant policy IDs. Product and inventory facts come from a seeded SQLite database.
- **Evaluation.** The notebook runs shopping and refund conversations, checks tool use and outcomes, and scores retrieval, groundedness, and policy compliance separately. It includes fixed examples for testing the evaluators and sends live traces and scores to Phoenix.

## Quick start

To try the chat, configure `ANTHROPIC_API_KEY` and run these commands from the workspace root.

```powershell
cd 5.7_C1M5_Assignment_completed
python -m pip install -e "./MR1_Northwind_Apparel_Project[chat]"
python MR1_Chat.py
```

Open the local URL shown in the terminal. Choose an example or type your own question, then press **Send**.

To explore the evaluation, open [MR1_Complete_Eval.ipynb](5.7_C1M5_Assignment_completed/MR1_Complete_Eval.ipynb) in the course Python 3.11 environment. The notebook starts local Phoenix as needed and uses the project `mr3_shopping_agent_eval`. Its initialization cell resets that Phoenix project when run.

See the [policy handbook](5.7_C1M5_Assignment_completed/MR1_policy_handbook.md) and [agent package README](5.7_C1M5_Assignment_completed/MR1_Northwind_Apparel_Project/README.md) for more detail.
