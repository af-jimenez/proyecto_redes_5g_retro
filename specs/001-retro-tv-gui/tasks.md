---
description: "Task list for 5G Retro TV GUI implementation"
---

# Tasks: 5G Retro TV GUI

**Input**: Design documents from `/specs/001-retro-tv-gui/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/open5gs_api.md

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic folder configuration.

- [x] T001 Create `retro_gui/` and `retro_gui/assets/` directories.
- [x] T002 Initialize `venv` and `pip install pygame requests networkx` (Quickstart logic).
- [x] T003 Create base file structure (`main.py`, `crt_effects.py`, `ui_components.py`, `docker_control.py`, `network_graph.py`, `subscriber_api.py`).

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core Pygame infrastructure, visuals, and main loop that MUST be complete before ANY user story can be implemented.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [x] T004 Implement Pygame 60fps main loop in `retro_gui/main.py` with standard quit handlers.
- [x] T005 Implement layout rendering function in `retro_gui/ui_components.py` splitting screen 60/40.
- [x] T006 Implement visual screen shaders (scanlines, phosphor, barrel distortion) inside `retro_gui/crt_effects.py`.

**Checkpoint**: Foundation ready - the base Pygame window rendering a blank CRT works successfully. User story implementation can now begin in parallel.

---

## Phase 3: User Story 1 - Full Network Startup (Priority: P1) 🎯 MVP

**Goal**: As a network operator, I want to power on the 5G network using a retro TV knob so that all components are deployed smoothly behind the scenes while I observe the command logs.

**Independent Test**: Can be tested by clicking the UI power switch and verifying Docker containers boot and terminal output is correctly queued to the UI.

### Implementation for User Story 1

- [x] T007 [P] [US1] Create the Terminal UI class (typewriter log rendering) inside `retro_gui/ui_components.py`.
- [x] T008 [P] [US1] Implement `start_network()` method using `subprocess.Popen` in a new `threading.Thread` with a synchronized `queue.Queue` inside `retro_gui/docker_control.py`.
- [x] T009 [US1] Connect the terminal log Queue to the Monitor panel in `retro_gui/main.py`.
- [x] T010 [US1] Wire the Power switch knob state to initialize `start_network()` the `retro_gui/main.py`.

**Checkpoint**: At this point, User Story 1 should be fully functional. The Pygame App will boot the 5G network on command.

---

## Phase 4: User Story 2 - Real-Time Dashboard and Architecture Graph (Priority: P2)

**Goal**: Once the network is powered on, observe an interactive architecture mapping of the 5G components.

**Independent Test**: Verified by seeing the graph nodes (UE, gNB, AMF) populate and draw correctly when the environment status transitions to Active.

### Implementation for User Story 2

- [x] T011 [US2] Implement node positioning and Edge generation logic using `networkx` inside `retro_gui/network_graph.py`.
- [x] T012 [US2] Develop custom Pygame draw methods mapping NetworkX data to lines and geometric shapes.
- [x] T013 [US2] Integrate the drawing method into the Left Monitor panel in `retro_gui/main.py` and switch visibility from terminal logs to graph when active.

**Checkpoint**: At this point, User Stories 1 AND 2 should work independently mapping live states.

---

## Phase 5: User Story 3 - Subscriber Management (Priority: P2)

**Goal**: Add, list, and remove subscribers directly from the retro TV controls panel to easily introduce user devices.

**Independent Test**: Adding a subscriber via the retro UI correctly creates the document in the DB over port 9999.

### Implementation for User Story 3

- [x] T014 [P] [US3] Build `SubscriberApi` class with the REST logic (auth admin/1423, POST, GET, DELETE) in `retro_gui/subscriber_api.py`.
- [x] T015 [P] [US3] Create forms and List viewer UI elements in `retro_gui/ui_components.py` for the right panel.
- [x] T016 [US3] Connect GUI Form Submission callbacks to execute methods from `SubscriberApi` in `retro_gui/main.py`.

**Checkpoint**: Subscriber CRUD operations fully functional.

---

## Phase 6: User Story 4 - Network Teardown (Priority: P3)

**Goal**: Cleanly power down the system using the TV switch to release resources safely.

**Independent Test**: Turning the knob OFF correctly sends the down sequence without breaking the GUI loop.

### Implementation for User Story 4

- [x] T017 [US4] Implement `stop_network()` thread logic to execute down and reset scripts in `retro_gui/docker_control.py`.
- [x] T018 [US4] Add handler in `retro_gui/main.py` to trigger teardown on switch off and change the status LED to Red.

**Checkpoint**: All user stories should now be independently functional.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories.

- [x] T019 Update UI aesthetics, painting the decorative retro keyboard at the bottom of the right panel inside `retro_gui/ui_components.py`.
- [x] T020 Enforce thread closing cleanup: Ensure any running `docker_control.py` thread yields or is killed when Pygame exits cleanly.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies.
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories.
- **User Stories (Phase 3+)**: All depend on Foundational phase completion. Proceed sequentially as defined in Spec.

### Parallel Opportunities

- UI logic (adding forms or terminal components) can be programmed concurrently with API Wrappers and the Subprocess handlers before being integrated into `main.py`.
- US2 and US3 do not strictly depend on each other and can be accomplished out of order.

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Verify startup sequence accurately spins up `docker_open5gs`.

### Incremental Delivery
Subsequent stories build upon the MVP to finalize the entire specification. Follow tasks tightly keeping strict single-responsibility boundaries for each file module.
