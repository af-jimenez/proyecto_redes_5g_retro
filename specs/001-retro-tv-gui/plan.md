# Implementation Plan: 5G Retro TV GUI

**Branch**: `001-retro-tv-gui` | **Date**: 2026-04-09 | **Spec**: [specs/001-retro-tv-gui/spec.md](spec.md)
**Input**: Feature specification from `/specs/001-retro-tv-gui/spec.md`

## Summary

Build a Python GUI utilizing Pygame to simulate an antique wooden CRT television, acting as an interactive dashboard to control a local 5G Standalone network (via Docker Compose) and manage subscribers (via Open5GS REST API).

## Technical Context

**Language/Version**: Python 3.10  
**Primary Dependencies**: `pygame` (2.x), `requests`, `networkx`  
**Storage**: N/A (stateless GUI, talks to Open5GS MongoDB via REST API)
**Testing**: `unittest` mock tests for subprocesses and REST API  
**Target Platform**: Linux Desktop (running locally over `/home/andres/docker_open5gs`)
**Project Type**: Python Desktop Application (Pygame GUI)  
**Performance Goals**: Minimum 30 fps, preferably 60 fps for smooth CRT flickering/scanlines  
**Constraints**: Subprocesses must be strictly threaded to refrain from blocking the interface  
**Scale/Scope**: Local network administration  

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Exclusive Working Directory for GUI**: PASS. All planned files reside in `retro_gui/`.
- **II. Explicit Tech Stack**: PASS. Python 3.10, pygame, networkx, and requests.
- **III. Aesthetics**: PASS. CRT effects and wooden frame explicitly designed in modules.
- **IV. Two-Panel Layout**: PASS. UI explicitly implements Monitor and Controles sections.
- **Network Deployment Rules**: PASS. Threaded docker_control will automate EXACT given sequences.

## Project Structure

### Documentation (this feature)

```text
specs/001-retro-tv-gui/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # To be executed
```

### Source Code (repository root)

```text
retro_gui/
├── main.py                  # Entry point, event loop
├── crt_effects.py           # CRT shaders/visual filtering
├── docker_control.py        # Threaded OS sub-process orchestration
├── network_graph.py         # NetworkX positioning and drawing logic
├── subscriber_api.py        # Open5GS API interface
├── ui_components.py         # Widgets, terminal view, input boxes
└── assets/                  # Frame image and fonts
```

**Structure Decision**: The modular Python structure as requested clearly maps responsibilities across separate files, strictly contained in `retro_gui/`.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

*No violations.*
