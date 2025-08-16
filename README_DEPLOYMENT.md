# MØIRAI Free Deployment Guide

## Zero-Cost Hosting Options

MØIRAI is designed for completely free operation without any hosting dependencies.

### Option 1: P2P Mesh Network (Recommended)

**Run a standalone mesh node:**
```bash
python mesh_launcher.py --node-id my_node
```

**Features:**
- Automatic peer discovery
- Consent-based security
- Direct P2P communication
- Interactive command interface
- No hosting costs

**Commands in mesh mode:**
- `/peers` - List discovered nodes
- `/status` - Show node status  
- `/broadcast <message>` - Send to all peers
- `@echo Hello` - Talk to MØIRAI agents
- `/quit` - Exit

### Option 2: IPFS Distributed Hosting

**Deploy to IPFS:**
```bash
python ipfs_deployment.py
```

**Features:**
- Distributed file storage
- Global accessibility
- No server requirements
- Zero hosting fees
- Permanent availability

**Access Methods:**
- IPFS Gateway: `https://ipfs.io/ipfs/<hash>`
- Local Gateway: `http://localhost:8080/ipfs/<hash>`
- Direct IPFS: `ipfs://<hash>`

### Option 3: Local Machine

**Run locally:**
```bash
python main.py
```
- Access at `http://localhost:5000`
- Full web interface
- All agent features
- Private deployment

## Public Access Without Replit

### Home Network Setup
1. **Port Forwarding**: Forward port 5000 to your machine
2. **Dynamic DNS**: Use free services like No-IP or DuckDNS
3. **Mesh Discovery**: Enable port 7777 for P2P discovery

### Free Hosting Alternatives
- **GitHub Pages**: Host static IPFS interface
- **Netlify/Vercel**: Free tier deployment
- **IPFS Pinning**: Use free pinning services
- **Raspberry Pi**: Low-cost always-on node

## Network Architecture

```
Internet
    ↓
IPFS Network ←→ P2P Mesh ←→ Local Nodes
    ↓              ↓           ↓
Web Access    Direct Mesh   Full Control
```

## Security Features

- **Guardian Validation** (😾): AI-powered security analysis
- **Consent Protocol** (🞵): Peer permission system
- **Trust Scoring**: Automatic peer reputation
- **RA-Gated Security**: Multi-layer validation

## Cost Breakdown

| Method | Setup Cost | Monthly Cost | Features |
|--------|-----------|--------------|----------|
| P2P Mesh | $0 | $0 | Full networking |
| IPFS | $0 | $0 | Global access |
| Local | $0 | Electricity | Complete control |
| Home Server | $50-200 | $5-20 | 24/7 availability |

## Getting Started

1. **Download** the code from this repository
2. **Install** dependencies: `pip install -r requirements.txt`
3. **Choose** deployment method:
   - Quick test: `python main.py`
   - P2P network: `python mesh_launcher.py`
   - IPFS hosting: `python ipfs_deployment.py`

## Advanced Configuration

### Mesh Networking
- Change discovery port: `--port 8080`
- Disable agents: `--no-agents`
- Daemon mode: `--daemon`

### IPFS Options
- Custom gateway
- Pinning services
- Content distribution

### Security Settings
- Firewall configuration
- Peer whitelisting
- Encryption settings

MØIRAI is built for true decentralization - no single point of failure, no hosting costs, no corporate dependencies.