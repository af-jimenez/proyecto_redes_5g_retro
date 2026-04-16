# Open5GS Subscriber API Contract

## Expectations

**Base URL**: `http://localhost:9999/api/db/Subscriber`
**Auth**: Session or Basic Auth using `admin:1423`.

### Supported Methods
- **GET**: Fetch all deployed subscribers.
- **POST**: Add a new UE definition payload with keys `{imsi, auth: {ki, opc}}`.
- **DELETE**: Delete subscriber profile (URL parameter specific to API version).
