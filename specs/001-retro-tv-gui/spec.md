# Feature Specification: 5G Retro TV GUI

**Feature Branch**: `001-retro-tv-gui`  
**Created**: 2026-04-09  
**Status**: Draft  
**Input**: User description: "Construir una aplicación GUI en Python con Pygame que simule un televisor antiguo de madera con perilla..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Full Network Startup (Priority: P1)

As a network operator, I want to power on the 5G network using a retro TV knob so that all components are deployed smoothly behind the scenes while I observe the command logs.

**Why this priority**: Core functionality needed to spin up the actual 5G environment.

**Independent Test**: Can be fully tested by clicking the power button and verifying that network services start without error and the terminal monitor shows the deployment logs.

**Acceptance Scenarios**:

1. **Given** the application is running and network is off, **When** the user switches the power to ON, **Then** the system automatically runs environment preparation, brings up network services, initializes users, and changes the status LED to Green.
2. **Given** the power is turning on, **When** background processes execute, **Then** the terminal outputs are streamed in real-time on the Left Panel with a typewriter effect.

---

### User Story 2 - Real-Time Dashboard and Architecture Graph (Priority: P2)

As a network operator, once the network is powered on, I want to see an interactive architecture mapping of the 5G components.

**Why this priority**: Crucial for observability and understanding the state of the network architecture once active.

**Independent Test**: Can be tested by verifying that nodes like UE, gNB, AMF, UPF, and their standard interfaces are displayed correctly when the network deployment completes.

**Acceptance Scenarios**:

1. **Given** the 5G network has successfully started, **When** the sequence finishes, **Then** the terminal view switches to a graph mapping all system nodes and their labeled interfaces.

---

### User Story 3 - Subscriber Management (Priority: P2)

As a network operator, I want to add, list, and remove subscribers directly from the retro TV controls panel to easily introduce user devices to the network.

**Why this priority**: Critical to inject and manage simulated terminals or actual endpoints connecting to the core.

**Independent Test**: Can be fully tested by querying the subscriber database via the REST API to verify insertions and deletions.

**Acceptance Scenarios**:

1. **Given** the GUI is active, **When** the user inputs an IMSI, Ki, and OPc and selects Add, **Then** the subscriber is enrolled in the core database.
2. **Given** the GUI is active, **When** the user requests a list of subscribers, **Then** a list of currently enrolled identities is retrieved and displayed.

---

### User Story 4 - Network Teardown (Priority: P3)

As a network operator, I want to cleanly power down the system using the TV switch to release resources safely.

**Why this priority**: Required for reproducible runs, environment cleanliness, and preventing zombie processes.

**Independent Test**: Can be tested by switching OFF and observing the resource destruction processes running correctly without hanging the interface.

**Acceptance Scenarios**:

1. **Given** the network is running (LED Green), **When** the user switches the power to OFF, **Then** destruction commands initiate, the graph disappears, and the LED turns Red.

### User Story 5 - Bugfix Iteration: Docker, API Session, and Static Graph (Priority: P1)

As a network operator and developer, I want to ensure the system is stable by fixing the bash logic, correctly managing the API REST session with express-session cookies, and rendering the 3GPP graph statically to avoid visual overlaps.

**Why this priority**: These are critical bugfixes required for the current implementation to function reliably.

**Independent Test**: Can be tested by observing the 10s wait and successful execution of the installation script; successfully fetching/adding subscribers through the GUI without authentication errors; and visually confirming the nodes do not overlap and are drawn left-to-right.

**Acceptance Scenarios**:

1. **Given** the Docker sequence, **When** launching the core, **Then** it must ONLY use the logic that waits 10 seconds and executes `subprocess.Popen(['/home/andres/docker_open5gs/installation.sh', '-hss'], env=custom_env)`, removing all old/dead code.
2. **Given** the `subscriber_api.py` and WebUI, **When** performing subscriber operations, **Then** it MUST use `requests.Session()` to first POST to `http://localhost:9999/api/auth/login` (admin:1423), and reuse that session for `http://localhost:9999/api/db/Subscriber` GET/POST/DELETE methods, with the UI hooked up correctly.
3. **Given** the Network Graph, **When** it is rendered, **Then** a fixed layout dictionary (X, Y) MUST be used instead of `nx.spring_layout` to organize nodes in a 5G SA architecture: [UE] -> [gNB] -> [AMF / UPF] -> [UDM / UDR / SMF] -> [Internet] with (N2, N3, N4, N8, N10, N11) interfaces.

### User Story 6 - Bugfix Iteration 2: Fallback CRUD and Virtual Keyboard (Priority: P1)

As a network operator, I need the application's CRUD operations to be foolproof via GUI and for the virtual keyboard to allow actual text inputs to be used for these actions.

**Why this priority**: Absolute priority to ensure CRUD functions never fail silently if WebUI is missing, and to allow dynamic subscriber management based on user input.

**Acceptance Scenarios**:

1. **Given** the `SubscriberApi`, **When** a REST DB add/delete operation is requested, **Then** it must still first try the API, BUT if the WebUI fails (e.g. login fails or connection error), it MUST implement a fallback executing the `installation.sh` script via `docker exec udr /open5gs/misc/db/open5gs-dbctl` or similar, guaranteeing the subscriber is loaded.
2. **Given** the keyboard rectangle `[ Q W E R T Y ]` in `main.py`, **When** the user clicks on it and types, **Then** it acts as an Input Box collecting the text.
3. **Given** the Input Box text, **When** the user clicks "Add Subscriber" or "Delete Subscriber", **Then** the value currently captured in the input box is used as the IMSI for the API/fallback call request.
4. **Given** any Core response (API JSON or bash success/fail), **When** received, **Then** it MUST be queued to `docker.log_queue` to visualize the result inside the green CRT terminal.
5. **Given** `docker_control.py`, **When** executing the sequence, **Then** all residues except the 10-second timer and initial `installation.sh` execution must remain strictly purged.

### User Story 7 - Bugfix Iteration 3: Open5GS API Endpoint and Schema Compliance (Priority: P1)

As a developer, I need the Subscriber CRUD operations to precisely match the Open5GS WebUI schema and routing expectations to prevent 404/400 errors during additions and deletions.

**Why this priority**: The previous implementation used an outdated `/api/db/Subscriber` endpoint and missing schema properties, resulting in failed DB assertions despite successful authentication.

**Acceptance Scenarios**:

1. **Given** the `SubscriberApi`, **When** issuing GET or POST requests, **Then** it MUST explicitly hit the `http://localhost:9999/api/subscriber` endpoint.
2. **Given** the `SubscriberApi`, **When** issuing a DELETE request, **Then** it MUST hit the `http://localhost:9999/api/subscriber/{imsi}` endpoint.
3. **Given** the POST payload, **When** submitting a new subscriber, **Then** it MUST follow the strict JSON schema provided by the specification including `subscriber_status`, `network_access_mode`, `ambr`, and nested `qos`/`pcc_rule` objects.
4. **Given** a failed API response, **When** returning to the GUI loop, **Then** `main.py` MUST parse and push the `response.status_code` and `response.text` to the `docker.log_queue` for rendering on the CRT terminal window to aid debugging.
5. **Given** the `ControlsPanel` input box, **When** Add or Delete buttons are clicked, **Then** it MUST read the user's text, falling back to a default value of `001010000010001` if the input is empty or None.

### User Story 8 - Clean Subscriber List Display and JSON Dump (Priority: P2)

As a network operator, I want the output of the "List Subscribers" button to be parsed nicely on the retro terminal rather than seeing a wall of raw JSON, while saving the raw JSON object to a local file for deeper backup or inspection.

**Why this priority**: The raw JSON of all subscribers is unreadable on a small CRT Pygame terminal and overflows the queue. Proper parsing enhances UX.

**Acceptance Scenarios**:

1. **Given** the `ControlsPanel`, **When** the real-time "List Subscribers" callback fires, **Then** it MUST parse the list and output single summarized lines to the terminal like `[+] IMSI: <imsi> | Status: Registrado`.
2. **Given** the raw JSON received from the API, **When** processed, **Then** the application MUST save the full JSON payload successfully to a local file `subscribers_dump.json`.
3. **Given** the successful dump of the JSON, **When** finished, **Then** it MUST print a confirmation `[INFO] Detalles completos exportados a subscribers_dump.json.` on the CRT terminal.

### User Story 10 - Bugfix Iteration 4: Docker Monitor Refactor (gNB, Internet, UE Nodes) (Priority: P1)

As a network operator, I need the topology monitor to correctly reflect the states of the gNB, Internet, and UE nodes which are currently erroneously shown as 'not_found', implementing specific health checks and log parsing instead of simple container name matching.

**Why this priority**: Without these fixes, the entire left side of the network graph appears broken (gray), hiding crucial real-time status of the radio network and user equipment.

**Independent Test**: Can be tested by manually observing log prints showing the verification steps (gNB matches, internet connection passes/fails, fake UE log parses successfully).

**Acceptance Scenarios**:

1. **Given** the active docker collector, **When** evaluating the `gNB` node, **Then** it MUST map the node strictly to the physical container name `srsgnb` via a name-mapping dictionary, updating the `gNB` node correctly.
2. **Given** the active docker collector, **When** evaluating the `Internet` node, **Then** it MUST NOT look for a docker container. Instead, it MUST use a helper `check_internet_access()` to perform a socket check against `8.8.8.8:53`. Its color depends entirely on this check.
3. **Given** the active docker collector, **When** evaluating the `UE` node, **Then** it MUST parse the most recent logs of the `srsgnb` container. If it successfully finds patterns like "RRC connected", "PDU session established", or an IMSI, it marks the UE node as `running`.
4. **Given** the code implementation, **When** testing prior to commit, **Then** developers MUST print debug logs demonstrating simulated conditions: verifying gNB matches srsgnb, simulating internet loss (socket fail), and parsing a manually injected fake log line for the UE attach.

### Edge Cases

- What happens if the network orchestration engine (container system) fails to start a service?
- What happens when the REST API connection times out or credentials fail?
- Can the user interact with the ON/OFF switch rapidly during intermediate boot phases?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST render a main graphical window divided into two primary sections (60% Left Monitor, 40% Right Controls).
- **FR-002**: System MUST render retro technology visual effects on the Left panel (scanlines, random flicker, phosphor glow, curved screen simulation).
- **FR-003**: System MUST execute and stream output of operating system commands transparently without blocking the visual interface.
- **FR-004**: System MUST execute multi-step provisioning sequences for network startup and teardown on asynchronous paths.
- **FR-005**: System MUST render a directed architecture graph featuring 3GPP nodes (UE, gNB, AMF, SMF, UPF, UDM, UDR, NRF, AUSF, PCF, NSSF, BSF, SCP, Internet) linked by standardized interfaces.
- **FR-006**: System MUST authenticate with the designated database API to perform Subscriber CRUD operations based on form inputs.
- **FR-007**: System MUST utilize a supplied exterior wooden frame design pattern for its visual boundary.
- **FR-008**: System MUST display a simulated decorative retro keyboard beneath the main controls panel.

### Key Entities

- **Subscriber**: Represents a device attempting to connect to the core. Key attributes: IMSI, Ki, OPc.
- **Network Node**: Represents a logical grouping in the standalone architecture.
- **Interface Edge**: Logical links connecting two nodes.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The graphical interface maintains a smooth, stutter-free frame rate while background networking tasks process.
- **SC-002**: The user can spin up and tear down the network 100% of the time with a single interaction, automating the 4+ steps completely.
- **SC-003**: Subscriber lists fetch, parse, and display within 2 seconds of request.
- **SC-004**: The output terminal correctly scrolls and renders 100% of standard output lines emitted from the provisioning scripts.

## Assumptions

- The environment runs as a superuser session, bypassing any interactive prompts during process execution.
- Port 9999 is correctly established and the `admin/1423` credentials are immutable for this configuration.
- The `retro_gui/assets/` directory exists and has the referenced mockup image readily available to act as the visual frame.
