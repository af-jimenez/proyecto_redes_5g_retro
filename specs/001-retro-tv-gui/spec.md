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
