# Virtualising the Nebula Privacy-Preserving Data Delivery System

A complete software-only simulation of the [Nebula](https://github.com/nebula-project) data delivery system, replacing physical ESP32 hardware with Ubuntu virtual machines, compiled Rust firmware with a Python relay agent, and a broken Rust cryptographic library with a compatible Python mock.

Built as part of SIT724 Research Project at Deakin University, 2026.

---

## What This Project Does

The original Nebula system requires:
- Physical ESP32 microcontroller chips as data mules
- A compiled Rust cryptographic library (`anonymous-tokens`) that fails to build on modern Rust
- Real embedded sensor credentials

This project replaces all of that with pure software, and adds **multi-hop relay capability** that the original system never had.

---

## Repository Structure

```
nebula-virtualised/
│
├── relay_mule.py            # Replaces ESP32 C firmware. Runs inside each Ubuntu VM.
│                            # Delivery loop (every 5s) + HTTP relay server on port 9000
│
├── nebula_controller.py     # Network topology controller. Runs on Windows host.
│                            # Simulates mule movement in 200x200m space.
│                            # Connects/disconnects VirtualBox adapters via VBoxManage.
│
├── tokenlib_mock.py         # Python mock of the anonymous-tokens Rust library.
│                            # Identical function signatures and return types.
│                            # Injected into Docker image — no server code changes needed.
│
├── Dockerfile               # Modified Nebula Dockerfile.
│                            # Key addition: COPY tokenlib_mock.py tokenlib.py
│
├── credentials/
│   ├── sensor_keypair.pem   # Fake ECC keypair generated with OpenSSL (P-256)
│   └── provider_keypair.bin # Mock binary keypair for token provider
│
├── data/
│   ├── baseline_results.csv       # Raw delivery logs — 0.5 m/s movement speed
│   ├── partial_results.csv        # Raw delivery logs — 2.0 m/s movement speed
│   ├── high_mobility_results.csv  # Raw delivery logs — 5.0 m/s movement speed
│   └── parameter_sweep.csv        # Range threshold variation results (60-120m)
│
├── docs/
│   ├── thesis.pdf           # Full research thesis (SIT724 submission)
│   └── architecture.png     # System architecture diagram
│
└── README.md
```

---

## How It Works

### Three Original Nebula Components

| Component | Original | This Project |
|-----------|----------|--------------|
| Cloud backend | Docker (provider :8000, app server :8080) | Same — unchanged |
| Mules | Physical ESP32 chips running C firmware | Ubuntu 25.04 VMs running relay_mule.py |
| Crypto library | anonymous-tokens Rust (fails to build) | tokenlib_mock.py (Python, API-compatible) |

### What Was Added

**Multi-hop relay** — If a mule loses cloud connectivity, it automatically:
1. Detects the failure (POST to port 8000 fails)
2. Queries peer mules via HTTP on port 9000
3. Forwards its data payload to the first available peer
4. The peer executes the full Nebula protocol on its behalf
5. Data is delivered — nothing is lost

**Dynamic network controller** — Simulates physical movement:
- Places 4 mules in a 200×200m virtual space with random velocity vectors
- Every 5 seconds: updates positions, calculates all pairwise distances
- If two mules are within 80m → connects their VirtualBox Host-Only adapter
- If beyond 80m → disconnects it
- This directly triggers relay behaviour in the mules — they respond autonomously

---

## System Requirements

- Windows 10/11 host machine
- Oracle VirtualBox 7.0+
- Docker Desktop for Windows
- Python 3.10+ (on host, for nebula_controller.py)
- 4× Ubuntu 25.04 VMs (2GB RAM, 25GB storage each)

---

## Setup Instructions

### Step 1 — Clone this repo
```bash
git clone https://github.com/YOUR_USERNAME/nebula-virtualised.git
cd nebula-virtualised
```

### Step 2 — Build and start the Docker backend
```bash
docker build -t nebula-provider .
docker run -d -p 8000:8000 nebula-provider
docker run -d -p 8080:8080 nebula-appserver
```

### Step 3 — Set up VirtualBox VMs
- Create 4 Ubuntu 25.04 VMs named `mule-vm-0` through `mule-vm-3`
- Each VM: 2GB RAM, 25GB storage
- Network Adapter 1: NAT
- Network Adapter 2: Host-Only Adapter

### Step 4 — Copy relay agent to each VM
```bash
scp relay_mule.py user@<vm-ip>:~/
```

### Step 5 — Start relay agent on each VM
```bash
# Run this inside each VM
python3 relay_mule.py --provider 192.168.56.1:8000 --appserver 192.168.56.1:8080 --peers <other-vm-ips>
```

### Step 6 — Start the network controller (on Windows host)
```bash
python nebula_controller.py --speed 2.0 --range 80
```

---

## Running Experiments

```bash
# Baseline scenario (slow movement)
python nebula_controller.py --speed 0.5 --range 80 --duration 1200 --log data/baseline_results.csv

# Partial connectivity scenario
python nebula_controller.py --speed 2.0 --range 80 --duration 1200 --log data/partial_results.csv

# High mobility scenario
python nebula_controller.py --speed 5.0 --range 80 --duration 1200 --log data/high_mobility_results.csv

# Parameter sweep (vary range threshold)
python nebula_controller.py --speed 2.0 --range 60 --duration 600 --log data/range60.csv
python nebula_controller.py --speed 2.0 --range 100 --duration 600 --log data/range100.csv
python nebula_controller.py --speed 2.0 --range 120 --duration 600 --log data/range120.csv
```

---

## Raw Data Format

Each CSV log file contains one row per delivery attempt:

```
timestamp, vm_id, outcome, latency_s, relay_used, relay_peer
2026-05-18 12:04:41, mule-vm-0, success_direct, 0.81, False, None
2026-05-18 12:04:46, mule-vm-1, success_relay, 2.13, True, mule-vm-2
2026-05-18 12:04:51, mule-vm-2, success_direct, 0.79, False, None
2026-05-18 12:04:56, mule-vm-3, failed, None, True, None
```

---

## Key Results

| Scenario | Success Rate | Avg Direct Latency | Avg Relay Latency |
|----------|-------------|-------------------|------------------|
| Baseline (0.5 m/s) | 100% | 0.8s | N/A |
| Partial (2.0 m/s) | 97.5% | 0.9s | 2.1s |
| High mobility (5.0 m/s) | 90.0% | 0.9s | 2.4s |

---

## Research Context

This project is a research artefact for:

** Research Project — Deakin University, 2026**

*Virtualising the Nebula Privacy-Preserving Data Delivery System: A Software-Only Simulation with Multi-Hop Relay and Dynamic Network Topology Control*

Full thesis available in `docs/thesis.pdf`.

---

## Acknowledgements

Original Nebula system: [nebula-project](https://github.com/nebula-project)

Anonymous-tokens Rust library: [crates.io/crates/anonymous-tokens](https://crates.io/crates/anonymous-tokens)

---

## License

This project is submitted for academic purposes at Deakin University. The original Nebula codebase retains its original licence.