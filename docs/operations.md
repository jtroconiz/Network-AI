# Operations Reference

> Cheat sheet: [INSTRUCTIONS-START-STOP.md](../INSTRUCTIONS-START-STOP.md)

> Run everything from **WSL** on the **native** Docker daemon, with **Docker Desktop closed**.
> Containerlab can only wire the cEOS links on native WSL Docker. Confirm with
> `docker info --format '{{.OperatingSystem}}'` → `Ubuntu ...` (not `Docker Desktop`).

## Start everything

### First time (full setup — all in WSL)

AI stack + specialist models:

```bash
cd /mnt/c/Users/<you>/Desktop/network-ai-lab
cp .env.example .env          # then set DEVICE_PASSWORD=admin
docker compose up -d --build

# Ollama: pull base weights and build the specialist models (once)
docker exec nal-ollama ollama pull qwen3:0.6b
docker exec nal-ollama ollama pull gemma3:4b
cp ollama/Modelfile        ollama/data/Modelfile
cp ollama/Modelfile.arista ollama/data/Modelfile.arista
docker exec nal-ollama ollama create cisco-specialist  -f /root/.ollama/Modelfile
docker exec nal-ollama ollama create arista-specialist -f /root/.ollama/Modelfile.arista
docker exec nal-ollama ollama list
```

Containerlab cEOS lab + bridge MCP to the lab network (required for live device tools):

```bash
cd lab/containerlab && sudo containerlab deploy -t topology-ceos.yml && cd ../..
docker network connect clab-network-ai-lab-mgmt nal-mcp
```

Open **http://localhost:8501** (Streamlit) or **http://localhost:8081** (Open WebUI).

### Daily start (already configured — WSL)

```bash
cd /mnt/c/Users/<you>/Desktop/network-ai-lab
docker compose up -d
docker network connect clab-network-ai-lab-mgmt nal-mcp

# only if you destroyed the lab previously:
cd lab/containerlab && sudo containerlab deploy -t topology-ceos.yml
```

Repeat `docker network connect` whenever `docker compose up` recreates `nal-mcp`. You do **not** need to rebuild the specialist models unless you changed `ollama/Modelfile*`.

### Verify after start (WSL)

```bash
docker ps --format "table {{.Names}}\t{{.Status}}"
docker exec nal-ollama ollama list
docker exec nal-mcp ping -c 2 172.20.30.11
curl -s http://localhost:5000/health
curl -s http://localhost:9000/health
```

### Ollama model options

| `.env` value | When to use |
|--------------|-------------|
| `qwen3:0.6b` | Default — fast, low RAM |
| `gemma3:4b` | Larger base model, better Spanish, no custom prompt |
| `cisco-specialist` | Cisco expert (built on `gemma3:4b`) |
| `arista-specialist` | Arista/EOS expert (built on `gemma3:4b`) |

To rebuild after editing a Modelfile (WSL):

```bash
cp ollama/Modelfile ollama/data/Modelfile
docker exec nal-ollama ollama create cisco-specialist -f /root/.ollama/Modelfile
docker compose up -d
```

## Stop everything (WSL)

```bash
cd /mnt/c/Users/<you>/Desktop/network-ai-lab
docker compose down

# tear down Containerlab lab (optional; frees CPU/RAM from cEOS nodes)
cd lab/containerlab
sudo containerlab destroy -t topology-ceos.yml --cleanup
```

| Goal | Command(s) |
|------|------------|
| Pause UI/LLM only | `docker compose down` |
| Free lab resources too | `docker compose down` + `containerlab destroy ... --cleanup` |

Model weights in `ollama/data/` persist across `docker compose down`; you do not need to pull or recreate the specialist models on the next start.

## Services

| Container | Port (host) | Role |
|-----------|-------------|------|
| nal-ollama | 11434 | Local LLM |
| nal-webui | 8081 | Open WebUI chat |
| nal-streamlit | 8501 | Main UI |
| nal-api | 9000 | FastAPI — D2 render, agent proxy, history |
| nal-agent | 8100 | ReAct agent (LangChain) |
| nal-mcp | 5000 | MCP tools (SSE + REST) |

## MCP tools

| Tool | Description |
|------|-------------|
| `get_device_info` | Hostname, version, uptime |
| `get_interfaces` | Interface status |
| `get_bgp_neighbors` | BGP peering state |
| `health_check_all` | Parallel device health |
| `run_show_command` | Arbitrary read-only CLI |
| `generate_config` | Jinja2 config render |
| `explain_config` | AI config explanation |
| `apply_config` | Push config (dry-run default) |
| `shutdown_interface` | Simulate link failure |
| `no_shutdown_interface` | Restore interface |

REST: `GET http://localhost:5000/api/tools`

## Data flows

**Live lab queries (Chat → Agent mode):**

```
Streamlit → api :9000 → agent :8100 → Ollama
                              └→ mcp :5000 → SSH → cEOS devices
```

**Dashboard / AI Analyst (pages 03–04):**

Reads `topology/profiles/{enterprise|lab}.json` via `TOPOLOGY_PROFILE`. Routing and device tables match D2. Metrics, syslog, and firewall data are simulated.

**D2 diagrams (pages 06–07):**

```
Streamlit → Backend /diagrams/d2/* → d2 CLI → SVG
```

## Health checks (WSL)

```bash
curl -s http://localhost:9000/health
curl -s http://localhost:5000/health
curl -s http://localhost:8100/health
docker exec nal-ollama ollama --version
```

## Rebuild one service (WSL)

```bash
docker compose up -d --build streamlit
docker compose up -d --build api
docker compose up -d --build mcp
docker network connect clab-network-ai-lab-mgmt nal-mcp
```

See [Start everything](#start-everything) and [Stop everything](#stop-everything) for full stack lifecycle.
