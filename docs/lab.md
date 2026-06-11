# Containerlab Network

## Topology

Four Arista cEOS devices in a spine-leaf BGP lab. Management network `172.20.30.0/24`.

| Device | Mgmt IP | ASN |
|--------|---------|-----|
| spine1 | 172.20.30.11 | 65001 |
| spine2 | 172.20.30.12 | 65002 |
| leaf1 | 172.20.30.21 | 65011 |
| leaf2 | 172.20.30.22 | 65012 |

Diagram: [lab/docs/lab_diagram.md](../lab/docs/lab_diagram.md)

## Deploy / destroy

Part of the full stack lifecycle — see [operations.md](operations.md#start-everything).
Run from **WSL** on the native Docker daemon (Docker Desktop closed).

```bash
cd lab/containerlab
sudo containerlab deploy -t topology-ceos.yml
sudo containerlab destroy -t topology-ceos.yml --cleanup
```

After deploy, connect MCP: `docker network connect clab-network-ai-lab-mgmt nal-mcp`

## Bridge MCP to lab

Required for SSH from MCP tools (WSL):

```bash
docker network connect clab-network-ai-lab-mgmt nal-mcp
```

## Important: ping from the host vs from MCP

- `ping 172.20.30.11` from the **WSL host** usually **fails** — the host is not on the Docker lab network.
- `docker exec nal-mcp ping 172.20.30.11` **works** when the bridge is connected.

## Device CLI (WSL)

```bash
docker exec -it clab-network-ai-lab-spine1 Cli
```

Default credentials: `admin` / value from `.env` (`DEVICE_PASSWORD`, default `admin`).

## Import cEOS image (one time)

```bash
docker import cEOS-lab-4.35.1F.tar ceos:4.35.1F
```
