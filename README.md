# network-ai-lab

Local, air-gapped **network AI toolkit** for engineers: Ollama LLM + LangChain agents + MCP tools + Containerlab cEOS lab + Streamlit UI.

Built as a practical synthesis of automation and AI training — see [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md).

## Features

- Chat with a local LLM or a **Network Agent** that queries real lab devices via MCP
- MCP tools: BGP, interfaces, health checks, show commands, config generate/apply
- D2 topology diagrams (AI-assisted and inventory-based)
- Arista cEOS spine-leaf lab (Containerlab)
- Optional Open WebUI for direct Ollama chat

## Architecture

```mermaid
flowchart LR
  Streamlit[Streamlit:8501] --> API[FastAPI_api:9000]
  API --> Agent[Agent:8100]
  Agent --> Ollama[Ollama:11434]
  Agent --> MCP[MCP:5000]
  MCP --> Lab[cEOS_Lab]
```

Full diagram: [docs/architecture.md](docs/architecture.md)

## Start / stop

**Prerequisites:** WSL2 (Ubuntu), **native Docker inside WSL**, Containerlab, cEOS image.  
Run everything from **WSL** with **Docker Desktop closed** — Containerlab can only wire the cEOS
links on the native WSL daemon. See [docs/troubleshooting.md](docs/troubleshooting.md).

### First time — start everything (all in WSL)

```bash
cd /mnt/c/Users/<you>/Desktop/network-ai-lab
cp .env.example .env          # then set DEVICE_PASSWORD=admin
docker compose up -d --build

docker exec nal-ollama ollama pull qwen3:0.6b
docker exec nal-ollama ollama pull gemma3:4b
cp ollama/Modelfile        ollama/data/Modelfile
cp ollama/Modelfile.arista ollama/data/Modelfile.arista
docker exec nal-ollama ollama create cisco-specialist  -f /root/.ollama/Modelfile
docker exec nal-ollama ollama create arista-specialist -f /root/.ollama/Modelfile.arista

cd lab/containerlab && sudo containerlab deploy -t topology-ceos.yml && cd ../..
docker network connect clab-network-ai-lab-mgmt nal-mcp
```

Open **http://localhost:8501**

### Daily start (WSL)

```bash
docker compose up -d
docker network connect clab-network-ai-lab-mgmt nal-mcp
```

### Stop everything (WSL)

```bash
docker compose down
# optional — tear down cEOS lab
cd lab/containerlab && sudo containerlab destroy -t topology-ceos.yml --cleanup
```

Full lifecycle: [INSTRUCTIONS-START-STOP.md](INSTRUCTIONS-START-STOP.md) · [docs/operations.md](docs/operations.md) · [docs/getting-started.md](docs/getting-started.md)

## Which doc to read

| Goal | Document |
|------|----------|
| Copy/paste start and stop commands | [INSTRUCTIONS-START-STOP.md](INSTRUCTIONS-START-STOP.md) |
| First-time setup (WSL + Docker) | [docs/getting-started.md](docs/getting-started.md) |
| Day-2 operations and MCP tools | [docs/operations.md](docs/operations.md) |
| Lab topology and SSH | [docs/lab.md](docs/lab.md) · [lab/docs/lab_diagram.md](lab/docs/lab_diagram.md) |

## Documentation

| Doc | Description |
|-----|-------------|
| [INSTRUCTIONS-START-STOP.md](INSTRUCTIONS-START-STOP.md) | Prerequisites, start/stop cheat sheet |
| [getting-started.md](docs/getting-started.md) | Full setup (WSL vs PowerShell) |
| [lab.md](docs/lab.md) | Containerlab deploy and SSH |
| [lab_diagram.md](lab/docs/lab_diagram.md) | Spine-leaf lab diagram |
| [operations.md](docs/operations.md) | Start/stop stack, services, MCP tools |
| [troubleshooting.md](docs/troubleshooting.md) | Dual Docker, missing pages, SSH |
| [demo.md](docs/demo.md) | 10-step demo script |
| [architecture.md](docs/architecture.md) | System design and data profiles |

## Streamlit pages

| Page | Data source |
|------|-------------|
| Chat (Agent mode) | Live MCP + lab |
| Network Tools | Live MCP |
| AI Diagrams (06) | LLM-generated D2 |
| Topology D2 (07) | Inventory profile JSON + api d2 CLI |
| Network Dashboard / AI Analyst | Inventory profile + simulated telemetry |

## Hardware

| | Minimum | Recommended |
|---|---------|-------------|
| RAM | 16 GB | 32 GB |
| GPU | — | NVIDIA 6+ GB VRAM |
| Disk | 20 GB | 50+ GB |

## Acknowledgments

This project would not be possible without **Eric Chou**, **William Collins**, **John Capobianco**, and **Scott**.  
Full credits: [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
