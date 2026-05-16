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

---

## Phase 8: User Story 5 - Bugfix Iteration (Priority: P1)

**Goal**: Fix the bash logic, correctly manage the API REST session, and render the 3GPP graph statically to avoid visual overlaps.

**Independent Test**: Can be tested by verifying successful Docker network sequence execution, successful API requests via GUI, and a static left-to-right nodes layout.

### Implementation for User Story 5

- [x] T021 [US5] Implement wait 10 seconds and run simple subprocess in `retro_gui/docker_control.py`. Remove any other dead subscriber uploading logic.
- [x] T022 [P] [US5] Use `requests.Session()` globally and authenticate at `/api/auth/login` before DB calls in `retro_gui/subscriber_api.py`.
- [x] T023 [US5] Connect the correct UI Form callbacks logically and display output on CRT terminal in `retro_gui/ui_components.py` & `retro_gui/main.py`.
- [x] T024 [P] [US5] Replace `nx.spring_layout` with a fixed topology visual coordinates map and correct interfaces in `retro_gui/network_graph.py`.

**Checkpoint**: At this point, the system should be fully stable and address all bugfixes.

---

## Phase 9: User Story 6 - Bugfix Iteration 2 (Priority: P1)

**Goal**: Guarantee fallback on CRUD operations if WebUI is missing, implement an interactive textual input box for the IMSI over the keyboard rectangle, and pipe operations to the CRT logs.

**Independent Test**: Can be tested by shutting down only the WebUI container and verifying if adding a subscriber via the GUI works via docker exec fallback. Or by typing a specific IMSI and seeing it reflected on screen and in DB.

### Implementation for User Story 6

- [x] T025 [US6] `retro_gui/ui_components.py`: Refactor `ControlsPanel` keyboard rectangle to act as a stateful Input Box reacting to KEYDOWN events for typing an IMSI string.
- [x] T026 [P] [US6] `retro_gui/subscriber_api.py`: Add `docker exec udr /open5gs/misc/db/open5gs-dbctl add <imsi>` (and corresponding delete logic) as a fallback mechanism for `add_subscriber` and `delete_subscriber`.
- [x] T027 [US6] `retro_gui/main.py`: Capture keyboard inputs to feed the new Input Box. Update Add and Delete Subscriber buttons to use the text currently typed instead of hardcoded strings. Ensure all API and Fallback boolean results are captured and sent to `docker.log_queue` to render on the CRT.
- [x] T028 [US6] `retro_gui/main.py` & `retro_gui/docker_control.py`: Final pass to ensure all docker_control routines are clean and strictly minimal.

**Checkpoint**: At this point, the GUI is fully interactive with the user keyboard and robust against API failures.

---

## Phase 10: User Story 7 - Bugfix Iteration 3 (Priority: P1)

**Goal**: Fully comply with Open5GS valid API JSON schema and routes endpoints, and show error output traces on the CRT GUI terminal.

**Independent Test**: Typing an IMSI and pressing Add should result in a successful API call yielding a 200/201 response. If it fails, the detailed JSON error from the WebUI `res.text` must be visibly output in the CRT log text.

### Implementation for User Story 7

- [x] T029 [US7] `retro_gui/subscriber_api.py`: Correct `base_url` routing to `/api/subscriber` instead of DB path, adjusting GET, POST, and DELETE calls.
- [x] T030 [US7] `retro_gui/subscriber_api.py`: Update `add_subscriber` POST payload to exactly match the complete mandatory WebUI schema (incl. `ambr`, `qos`, `pcc_rule`). Modify `add_subscriber` and `delete_subscriber` to return `(bool_success, string_message)` pairs to relay detailed error traces dynamically.
- [x] T031 [US7] `retro_gui/main.py`: Hard-wire the `ADD` / `DEL` callbacks to default to `001010000010001` if the input text is empty. Process the `(success, msg)` feedback outputting any HTTP errors or trace messages to the `docker.log_queue`.

**Checkpoint**: Core CRUD functionalities operate with perfect Open5GS endpoint schema compliance and provide debug insights continuously on failure.

---

## Phase 11: User Story 8 - Clean Subscriber List Display and JSON Dump (Priority: P2)

**Goal**: Refactor the output processing of the "List Subscribers" query to prevent Pygame terminal overflow, presenting parsed IMSIs and keeping the backend JSON intact within a data dump file.

**Independent Test**: Clicking "List Subscribers" accurately populates the terminal with one-line summaries (`[+] IMSI: <imsi> | Status: Registrado`) and successfully generates a `subscribers_dump.json` file in the project's root folder.

### Implementation for User Story 8

- [x] T032 [US8] `retro_gui/main.py`: Refactor `fetch_list()` nested function within the `btn_lst_sub_rect` block. Iterate the JSON array to print summarized IMSIs to the CRT via `docker.log_queue`, dump the full object via Python's `json` library into `subscribers_dump.json`, and append the success message.

**Checkpoint**: User sees clean network outputs on the GUI while retaining the ability to audit raw JSON responses via filesystem.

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

---

## Phase 12: User Story 9 - Real-Time Docker Container Status Monitoring (Priority: P1)

**Goal**: Monitor real-time container states using the Docker Python SDK and visually represent their status dynamically on the retro UI.

**Independent Test**: The network map updates colors automatically every 5 seconds without user intervention based on actual Docker container states (running, exited, not_found).

### Implementation for User Story 9

- [x] T033 [US9] `retro_gui/docker_control.py`: Implement `DockerStatusCollector` class with a thread running every 5 seconds that utilizes `docker.from_env()`. Collect statuses for all 5G SA and No-3GPP containers using `client.containers.list(all=True)` into a `{ 'nombre_nodo': 'estado' }` dictionary and expose it via a thread-safe structure (like a `queue` or shared dictionary).
- [x] T034 [P] [US9] `retro_gui/network_graph.py`: Modify `ArchitectureGraph.__init__` and `_build_graph` to include the No-3GPP containers (mongo, webui, grafana, metrics, portainer) disconnected from the main edge graph.
- [x] T035 [P] [US9] `retro_gui/network_graph.py`: Update the static layout positions (`self.raw_pos`). Ensure 5G SA nodes flow left to right in the center, and No-3GPP nodes align vertically/horizontally in an isolated area without group labels.
- [x] T036 [US9] `retro_gui/network_graph.py`: Update the `draw` method to accept a `status_dict` parameter. Render node colors dynamically based on the state: Green (`#00FF00`) for `running`, Retro Red (`#FF0000`) for `exited`/down, and Dark Gray for `not_found`/undeployed.
- [x] T037 [US9] `retro_gui/main.py`: Add polling/fetching of the `status_dict` from `DockerStatusCollector` in the main Pygame loop. Pass this dictionary to `graph.draw(screen, current_status_dict)` to redraw it automatically without restarting the application.
- [x] T038 [US9] `retro_gui/main.py`: Tie the start/stop initialization of the `DockerStatusCollector` to the existing GUI ON/OFF power button logic. On OFF, the status dict should correctly map all expected nodes to fallen or 'not_found' states.

---

## Phase 13: User Story 10 - Bugfix Iteration 4: Docker Monitor Refactor (Priority: P1)

**Goal**: Fix topology monitor misrepresenting gNB, Internet, and UE nodes.

**Independent Test**: Monitor debug outputs verify that gNB maps correctly, the socket correctly passes/fails for internet, and fake log matches UE connection.

### Implementation for User Story 10

- [ ] T039 [US10] `retro_gui/docker_control.py`: Add `NAME_MAP = {'GNB': 'srsgnb'}` dictionary to `DockerStatusCollector`. Update mapping logic in `_collect_loop()` to use the map and correctly report the gNB status via its physical container name.
- [ ] T040 [P] [US10] `retro_gui/docker_control.py`: Implement `check_internet_access()` using the `socket` library to ping `8.8.8.8:53`. Bypass Docker container checks for 'Internet' and evaluate its status directly using this check.
- [ ] T041 [US10] `retro_gui/docker_control.py`: Evaluate the `UE` node by explicitly fetching `tail` logs from the `srsgnb` container. Use regex or string matching for predefined successful connection prints (`RRC connected`, `PDU session established`, `imsi`). Set UE to `running` on match.
- [ ] T042 [US10] `retro_gui/docker_control.py`: Insert temporary variables with fake successful connection strings and offline test scenarios to force and output debug prints showcasing robust detection. Ensure logs are clearly identifiable in stdout.
- [ ] T043 [US10] `retro_gui/network_graph.py`: Verify that the GUI handles new states explicitly without regressions.

**Checkpoint**: The Docker topology correctly handles non-Docker logical nodes and physical name misalignments robustly.
