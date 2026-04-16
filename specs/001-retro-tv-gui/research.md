# Phase 0: Research

**Decision**: Use `threading.Thread` with a synced standard library `queue.Queue` pattern to pass STDOUT back to the Pygame main loop.  
**Rationale**: Enables `docker_control.py` to stream live terminal logs line-by-line without dropping the Pygame frame rate. Pygame event loop handles rendering queue contents each tick.  
**Alternatives considered**: `asyncio` with Pygame. Rejected because combining classic synchronous Pygame loops with `asyncio` is often error-prone and overly complex for sequential subprocess streaming.

**Decision**: Use built-in `subprocess.Popen` for shell tasks.  
**Rationale**: Seamlessly supports `communicate()` and `.stdout.readline`.
