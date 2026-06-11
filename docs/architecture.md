# Architecture

## Overview

`network-ai-lab` is a local, air-gapped network engineering toolkit:

- **Ollama** for on-prem LLM inference
- **LangChain** ReAct agent for tool orchestration
- **MCP** server exposing network operations as tools
- **Streamlit** UI for chat, dashboards, and diagrams
- **Containerlab** Arista cEOS spine-leaf lab for hands-on automation

## Component diagram

See [diagrams/l1_context.mmd](diagrams/l1_context.mmd) (paste into [Mermaid Live](https://mermaid.live)).

Additional views:

- [diagrams/l1_dataflow.mmd](diagrams/l1_dataflow.mmd) — what data moves where
- [diagrams/l1_runtime_ports.mmd](diagrams/l1_runtime_ports.mmd) — host ports and endpoints

## Layers

| Service (container) | Port | Responsibility |
|---------------------|------|----------------|
| `nal-streamlit` | 8501 | UI (Streamlit) |
| `nal-api` | 9000 | FastAPI — D2 diagrams, agent proxy, Q&A history |
| `nal-agent` | 8100 | ReAct agent (LangChain) |
| `nal-ollama` | 11434 | LLM inference |
| `nal-mcp` | 5000 | Network tools (SSH to lab) |
| `nal-webui` | 8081 | Optional Ollama chat UI |
| Containerlab | — | cEOS spine-leaf lab |

## Inventory profiles (design-time data)

Static topology is stored in JSON under `topology/profiles/`:

| Profile | File | Devices |
|---------|------|---------|
| `enterprise` | `enterprise.json` | 12-device enterprise demo |
| `lab` | `lab.json` | cEOS spine-leaf (`spine1`–`leaf2`) |

Set `TOPOLOGY_PROFILE=enterprise|lab` in `.env`. Dashboard, AI Analyst, and Topology D2 all read the same profile. MCP SSH tools always target the **lab** devices; MCP metadata is loaded from `lab.json`.

Loader: [topology/inventory_loader.py](../topology/inventory_loader.py).

## Data sources by page

| Page | Profile | Live MCP | Notes |
|------|---------|----------|-------|
| Chat (Agent mode) | — | Yes | SSH to lab devices |
| Network Tools | — | Yes | Live show commands |
| Network Dashboard | enterprise or lab | No | Device tables from inventory; metrics/syslog simulated |
| Network AI Analyst | enterprise or lab | No | Demo inventory data sent to LLM |
| Topology D2 (07) | enterprise or lab | No | Design inventory → D2 SVG |
| AI Diagrams (06) | — | No | User/LLM-authored D2 |

SQLite (`questions.db`) stores chat Q&A history only — not topology.

## Roadmap

**Phase 2 (out of scope v1):**

- SQLite/Postgres inventory DB
- Live dashboard polling from MCP
- D2 live overlay (BGP state on links)
- NetBox / logs MCP servers
- RAG over documentation
- Production auth and secrets management
