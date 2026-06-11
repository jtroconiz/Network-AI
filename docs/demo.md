# Demo Script

Use in **Streamlit → Chat → Network Agent (MCP tools)** or **Cursor** with MCP SSE (`http://127.0.0.1:5000/sse`).

Prerequisites: lab deployed, MCP connected to `clab-network-ai-lab-mgmt`.

1. "Run a health check on all devices"
2. "Show me BGP neighbors on spine1"
3. "Run 'show ip route' on leaf1"
4. "Shutdown Ethernet1 on spine1"
5. "Check BGP on leaf1 - what changed?"
6. "Run a health check - any issues?"
7. "Bring up Ethernet1 on spine1"
8. "Verify BGP on leaf1 is back to normal"
9. "Generate a BGP config for Cisco with ASN 65100 and neighbor 10.0.0.1"
10. "Explain this config: router bgp 65001, neighbor 10.0.1.1 remote-as 65011"

## Streamlit pages to explore

| Page | Purpose |
|------|---------|
| Chat | Direct LLM or Agent + MCP |
| Network Tools | Call MCP tools directly |
| AI Diagrams | Natural language → D2 SVG |
| Topology D2 | Inventory JSON → diagram |
| Architecture Diagrams | Mermaid stack reference |
| Network Dashboard | Synthetic demo metrics |
