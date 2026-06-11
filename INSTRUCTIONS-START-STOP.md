# Start / Stop — network-ai-lab

AI stack (Ollama + Streamlit + MCP + API + Agent) plus an Arista cEOS lab on Containerlab.

> **Important:** everything runs on the **native Docker daemon inside WSL** — **not** Docker Desktop.
> Containerlab needs to wire the cEOS fabric links, and it can only do that when Docker runs
> natively in the same WSL distro. If Docker Desktop is running it hijacks the Docker socket and
> the lab nodes never boot (stuck in `if-wait.sh` waiting for interfaces that never appear).
> **Keep Docker Desktop closed** (or disable its WSL integration for Ubuntu). Run all commands from **WSL**.

---

## 1. Prerequisites

- Windows 11 + **WSL2 (Ubuntu)**
- **Native Docker** installed inside WSL (`docker.io` / Docker CE) — service enabled
- **Containerlab** in WSL and the **cEOS image** imported (`ceos:4.35.1F`)
- **Docker Desktop closed** (or WSL integration disabled)

Import the cEOS image once (in WSL):

```bash
docker import cEOS-lab-4.35.1F.tar ceos:4.35.1F
```

### Confirm WSL uses native Docker (not Docker Desktop)

```bash
docker info --format '{{.OperatingSystem}} | {{.Name}}'
# Expected: Ubuntu 24.04 ... | <your-hostname>   (NOT "Docker Desktop / docker-desktop")
```

If it says `Docker Desktop`, close Docker Desktop, then in WSL:

```bash
sudo systemctl restart docker.socket docker.service
docker info --format '{{.OperatingSystem}}'   # must now show Ubuntu
```

---

## 2. Start — first time (all in WSL)

**A. AI stack**

```bash
cd /mnt/c/Users/<you>/Desktop/network-ai-lab
cp .env.example .env          # then set DEVICE_PASSWORD=admin
docker compose up -d --build
```

**B. Models** — pull one at a time, wait for each to finish:

```bash
docker exec nal-ollama ollama pull qwen3:0.6b
docker exec nal-ollama ollama pull gemma3:4b

# Specialist models (Modelfiles live in ollama/ and are mounted at /root/.ollama)
cp ollama/Modelfile        ollama/data/Modelfile
cp ollama/Modelfile.arista ollama/data/Modelfile.arista
docker exec nal-ollama ollama create cisco-specialist  -f /root/.ollama/Modelfile
docker exec nal-ollama ollama create arista-specialist -f /root/.ollama/Modelfile.arista
docker exec nal-ollama ollama list
```

- `qwen3:0.6b` — fast default. `gemma3:4b` — better answers / Spanish.
- `cisco-specialist` / `arista-specialist` — vendor experts built on `gemma3:4b`. Pick the model in the **Chat** page.

**C. Lab**

```bash
cd lab/containerlab
sudo containerlab deploy -t topology-ceos.yml
```

**D. Connect MCP to the lab network**

```bash
docker network connect clab-network-ai-lab-mgmt nal-mcp
```

---

## 3. Start — daily (all in WSL)

```bash
cd /mnt/c/Users/<you>/Desktop/network-ai-lab
docker compose up -d
docker network connect clab-network-ai-lab-mgmt nal-mcp
```

Models persist in `ollama/data/` — no need to pull/create again.
If you destroyed the lab, redeploy it (step 2C) and run `network connect` again.

---

## 4. Stop (all in WSL)

```bash
cd /mnt/c/Users/<you>/Desktop/network-ai-lab
docker compose down

# optional: free the lab nodes
cd lab/containerlab
sudo containerlab destroy -t topology-ceos.yml --cleanup
```

---

## 5. Open the app

(Open from your Windows browser — WSL2 forwards `localhost`.)

| Service | URL |
|---------|-----|
| Streamlit (main UI) | http://localhost:8501 |
| Open WebUI | http://localhost:8081 |
| API (FastAPI) | http://localhost:9000/docs |
| MCP health | http://localhost:5000/health |

---

## 6. Verify (WSL)

```bash
docker ps --format "table {{.Names}}\t{{.Status}}"
docker exec nal-ollama ollama list
docker exec nal-mcp ping -c 2 172.20.30.11
curl -s http://localhost:5000/health
curl -s http://localhost:9000/health
curl -s http://localhost:8100/health
```

Live MCP tool call (real device data, no LLM):

```bash
curl -s -X POST http://localhost:5000/api/call-tool \
  -H 'Content-Type: application/json' \
  -d '{"tool_name":"get_device_info","arguments":{"device":"spine1"}}'
```

---

## 7. Containers, ports, devices

| Container | Port | Role |
|-----------|------|------|
| nal-ollama | 11434 | Local LLM |
| nal-streamlit | 8501 | Main UI |
| nal-webui | 8081 | Ollama chat |
| nal-api | 9000 | FastAPI (D2, agent proxy, history) |
| nal-agent | 8100 | ReAct agent (LangChain) |
| nal-mcp | 5000 | MCP tools → devices |

cEOS lab: spine1 `172.20.30.11`, spine2 `.12`, leaf1 `.21`, leaf2 `.22` — login `admin` / `DEVICE_PASSWORD` in `.env`.

CLI on a device (WSL):

```bash
docker exec -it clab-network-ai-lab-spine1 Cli
```

---

## 8. Troubleshooting — lab nodes won't boot / MCP can't SSH

Almost always **Docker Desktop is running** and shadowing native WSL Docker.

Symptoms: `containerlab deploy` logs `failed to Statfs "/proc/<pid>/ns/net"`, devices reply to ping
but SSH (port 22) is refused, and inside a node only `eth0`/`lo` exist (no `eth1/2/3`).

Fix:

1. Close Docker Desktop completely (GUI **and** `com.docker.backend`), then `wsl --terminate docker-desktop`.
2. In WSL: `sudo systemctl restart docker.socket docker.service`
3. Confirm: `docker info --format '{{.OperatingSystem}}'` → `Ubuntu ...`
4. Redeploy the lab and re-run `docker network connect ... nal-mcp`.

Other checks: credentials in `.env` match the lab (`admin`/`admin`), `LAB_TYPE=ceos`, and the lab is deployed (`docker ps --filter name=clab-network-ai-lab`).
