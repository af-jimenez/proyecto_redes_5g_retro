<!-- Sync Impact Report:
- Version change: Initial Draft -> 1.0.0
- Modified principles: Replaced generic templates with specific rules for the Retro 5G TV GUI.
- Added sections: Core Principles, Network Control Rules.
- Removed sections: Stand-in templates.
- Templates requiring updates: ✅ None
- Follow-up TODOs: None.
-->
# Retro 5G TV GUI Constitution

## Core Principles

### I. Exclusive Working Directory for GUI
All GUI-specific code **MUST** reside exclusively in the `retro_gui/` subfolder. The application must not modify existing `.yaml`, `.sh`, or `.env` files located in the root directory (`/home/andres/docker_open5gs`).
Rationale: Ensures a clean separation between the user interface application and the network deployment artifacts.

### II. Explicit Tech Stack
The project **MUST** utilize Python 3.10 and Pygame 2.x for the graphical component. Network requests for API communication must use `requests` or `httpx`, and the architecture 5GC graph must be built with `networkx`.
Rationale: Mandated technology stack to enforce compatibility and performance for simulating hardware.

### III. Aesthetics & UI Identity
The program **MUST** simulate a retro wooden CRT television. The UI requires green phosphor text, scanlines, a simulated curved screen, random screen flicker, and simulated wooden frames. Reference images can be loaded from `retro_gui/assets/`.
Rationale: Delivering a highly thematic, engaging command console mimicking obsolete technology to control advanced 5G networks.

### IV. Two-Panel Layout
The interface **MUST** be divided into two main panels:
1. **Monitor (Left)**: Renders standard output/stderr of subprocesses in real-time, and draws a 5GC architecture graph (Nodos: UE, gNB, AMF, UDM, UDR, UPF, SMF) when the network is active.
2. **Controles (Right)**: Contains Power switch/knob, state LEDs, and Subscriber management interfacing with `localhost:9999/api/db/Subscriber` (credentials: admin/1423).
Rationale: Ensures control separation and clear observability.

## Network Control Rules

### Deployment Sequencing (ON)
The network **MUST** be brought up using background subprocesses on separate threads, executed from the root directory (`..` relative to `retro_gui/`) with the following uninterrupted sequence:
1. Carga de variables: `set -a && source .env && set +a`
2. Preparación del host: `ufw disable`, `sysctl -w net.ipv4.ip_forward=1`, `cpupower frequency-set -g performance`
3. Despliegue 5G: `docker compose -f sa-deploy.yaml up -d` and then `docker compose -f srsgnb.yaml up -d`
4. Carga de usuarios: `./installation.sh -hss`
Note: The Python script will run as superuser, so `sudo` prompts must not be handled in the GUI subprocess execution.

### Teardown Sequencing (OFF)
The network **MUST** be destroyed cleanly using the following sequence from the root directory:
1. Destrucción de red: `docker compose -f sa-deploy.yaml down -v` and `docker compose -f srsgnb.yaml down -v`
2. Limpieza de interfaces: `./reset.sh`

## Governance

Any change to the UI logic must not violate the deployment sequences or the directory isolation rules. The visual aesthetic is a hard constraint and must feature in PRs involving frontend updates.

**Version**: 1.0.0 | **Ratified**: 2026-04-09 | **Last Amended**: 2026-04-09
