# Chapter 9 - Deployment and Observability

Code for chapter 9 of *Generative AI with LangChain and LangGraph*, third edition. Targets **LangChain v1** (`langchain>=1.3`, `langgraph>=1.2`).

Everything in the first table runs with **no API key**: the models are scripted, so the tests and demos are deterministic. The one exception is `guardrails/classifier_demo.py`, which downloads an open 184M-parameter classifier from Hugging Face on first run.

| Section | File | What it does |
|---------|------|--------------|
| Guardrails | [guardrails/guards.py](guardrails/guards.py) | Middleware guards for a v1 agent: injection check on user input and on tool results, email redaction, an output guard, `reveal_hidden_text` for Unicode-tag smuggling, and `build_guarded_agent` to wire them |
| Guardrails | [guardrails/classifier_demo.py](guardrails/classifier_demo.py) | Runs `protectai/deberta-v3-base-prompt-injection-v2` on four prompts, then on its two blind spots (needs `transformers` and `torch`) |
| Testing | [tests/](tests/) | 24 pytest tests: tool calls, guards, routing with no model, checkpointer memory, the FastAPI app, mocked HTTP tools, cost helpers |
| Web service | [fastapi/main.py](fastapi/main.py) | FastAPI chat service around `create_agent`: per-thread memory, token streaming over a WebSocket, `/health` and `/ready` |
| Custom deployment | [custom/router_graph.py](custom/router_graph.py) | A graph that answers routine booking lookups in code and sends everything else to the agent |
| Managed deployment | [deployment/](deployment/) | `langgraph.json`, a graph with a scripted model, and a client that starts runs on `langgraph dev` |
| Managed deployment | [agentcore/](agentcore/) | The fee agent behind Amazon Bedrock AgentCore Runtime's HTTP contract with `BedrockAgentCoreApp` (`bedrock-agentcore` SDK); runs locally with no AWS account |
| MCP | [mcp/](mcp/) | A FastMCP server (stdio and token-protected streamable HTTP) and `MultiServerMCPClient` clients |
| A2A | [a2a_agents/](a2a_agents/) | A LangChain agent served over A2A with `a2a-sdk` 1.x, and a client that calls it as a tool |
| Observability | [tracing.py](tracing.py) | `trajectory()`: pairs each tool call with its output from an agent's messages |
| Observability | [langsmith_trace_demo.py](langsmith_trace_demo.py) | Five traced runs of a tool-calling agent with a scripted model, so a LangSmith project fills with readable traces without a model key; set `LANGSMITH_TRACING=true` and `LANGSMITH_API_KEY` |
| Cost | [cost.py](cost.py) | A two-model cascade with a relevance judge, and token accounting per model |
| CI | [../.github/workflows/chapter9.yml](../.github/workflows/chapter9.yml) | Lint and tests on every pull request that touches this chapter |

## Setup

```bash
pip install -r requirements.txt
pytest tests -q
```

This chapter's `requirements.txt` holds only what the tests and listings import, so a CI job installs in about a minute. The full book environment is the root `requirements.txt`. `langgraph dev` needs `pip install -U "langgraph-cli[inmem]"`, which is not in this file: unpinned, it makes pip backtrack through dozens of `opentelemetry` versions.

## Running the servers

```bash
# FastAPI chat service (needs ANTHROPIC_API_KEY, or set MODEL to another provider:model)
cd fastapi && python main.py          # http://127.0.0.1:8000

# LangGraph server, then a client (scripted model, no key)
cd deployment && langgraph dev        # http://127.0.0.1:2024
python sdk_client.py                  # in a second terminal

# MCP over stdio (the client starts the server itself)
cd mcp && python fee_client.py
# MCP over HTTP with a bearer token
FEE_SERVER_TOKEN=secret python fee_server_http.py &
FEE_SERVER_TOKEN=secret python fee_client_http.py

# AgentCore app on http://127.0.0.1:8080 (scripted model, no AWS account)
cd agentcore && python app.py
curl -X POST localhost:8080/invocations -H 'Content-Type: application/json' -d '{"prompt": "What does a change cost?"}'

# A2A: server, then client
cd a2a_agents && python fee_agent_server.py &
python fee_agent_client.py
```
