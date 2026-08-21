# Cycle Membership Management

Custom Frappe app for a rotating savings cycle (Gameya). People join a cycle at a numbered seat. Admins review members and requests in Desk using List View, Form View, and a Script Report.

Site used in this bench: `cycle.local`  
App name: `cycle_managment`

## What it does

- **Person** stores member identity, contact details, profile picture, and national ID images (front and back).
- **Cycle** stores `cycle_code`, duration (default 10 months), start date, a fixed seat count, and a **Join Requests** child table.
- **Join Cycle API** creates a request for a person on a cycle. Seat **4** is the default.
- Validation: the seat must exist, one active person per seat, and no duplicate active request for the same person.

## Setup

From the bench directory:

```bash
cd /path/to/bench-directory

# App is already in apps/cycle_managment. Install it on the site:
bench --site cycle.local install-app cycle_managment
bench --site cycle.local migrate
bench --site cycle.local clear-cache
bench start
```

Open Desk at `http://cycle.local:8001` (or the port in `sites/common_site_config.json`) and log in as Administrator.

If the site is not in `/etc/hosts` yet:

```bash
echo "127.0.0.1 cycle.local" | sudo tee -a /etc/hosts
```

## Data model

### Person

| Field | Type | Notes |
| --- | --- | --- |
| first_name | Data | required |
| last_name | Data | required |
| full_name | Data | read-only, first + last |
| national_id | Data | required, unique, used as document name |
| phone | Data (Phone) | |
| email | Data (Email) | |
| address | Small Text | |
| profile_pic | Attach Image | also the form image |
| national_id_front | Attach Image | |
| national_id_back | Attach Image | |

### Cycle

| Field | Type | Notes |
| --- | --- | --- |
| cycle_code | Data | required, unique, used as document name |
| duration | Int | default 10 months |
| start_date | Date | required |
| end_date | Date | read-only, start_date + duration |
| total_seats | Int | default 10 |
| join_request_count | Int | read-only, shown in List View |
| join_requests | Table (Join Request) | person, seat, date, status |

### Join Request (child table)

Person link, fetched name / phone / email, seat number (default **4**), request date, status (`Pending`, `Approved`, `Rejected`).

Pending and Approved occupy a seat. Rejected frees it so another person can take that seat.

## Admin views

1. Open workspace **Cycle Managment**.
2. **List View → Cycle** shows cycle code, start date, duration, and join request count.
3. Open a Cycle. The form shows cycle fields and the full **Join Requests** grid.
4. Click the Person link in a row to open the Person form (profile picture and national ID images).
5. Optional: report **Cycle Overview** lists each cycle with members, seats, and statuses.

## Join Cycle API

Endpoint:

```
POST /api/method/cycle_managment.api.join_cycle.join_cycle
```

Arguments:

| Name | Required | Default | Description |
| --- | --- | --- | --- |
| cycle | yes | | Cycle name (`cycle_code`) |
| person | yes | | Person name (`national_id`) |
| seat_number | no | `4` | Seat to request |

### Example: join seat 4

```bash
curl -s -X POST "http://cycle.local:8001/api/method/cycle_managment.api.join_cycle.join_cycle" \
  -H "Authorization: token <api_key>:<api_secret>" \
  -H "Content-Type: application/json" \
  -d '{
    "cycle": "GAMEYA-01",
    "person": "29801011234567",
    "seat_number": 4
  }'
```

Session cookie (from a logged-in browser) also works:

```bash
curl -s -X POST "http://cycle.local:8001/api/method/cycle_managment.api.join_cycle.join_cycle" \
  -H "Content-Type: application/json" \
  --cookie "sid=<session-id>" \
  -d '{"cycle": "GAMEYA-01", "person": "29801011234567"}'
```

Successful response:

```json
{
  "message": {
    "ok": true,
    "message": "Join request created for seat 4.",
    "cycle": "GAMEYA-01",
    "person": "29801011234567",
    "person_full_name": "Ahmed Hassan",
    "seat_number": 4,
    "status": "Pending",
    "request_date": "2026-08-20 17:00:00",
    "join_request_count": 1
  }
}
```

### Generate API keys

Desk → User → Administrator → API Access → Generate Keys.

### Demo data from bench console

```bash
bench --site cycle.local console
```

```python
import frappe
from frappe.utils import today
from cycle_managment.api.join_cycle import join_cycle

person = frappe.get_doc({
    "doctype": "Person",
    "first_name": "Ahmed",
    "last_name": "Hassan",
    "national_id": "29801011234567",
    "phone": "01000000000",
    "email": "ahmed@example.com",
    "address": "Cairo",
}).insert()

cycle = frappe.get_doc({
    "doctype": "Cycle",
    "cycle_code": "GAMEYA-01",
    "duration": 10,
    "start_date": today(),
    "total_seats": 10,
}).insert()

print(join_cycle(cycle=cycle.name, person=person.name, seat_number=4))
frappe.db.commit()
```

## Tests

```bash
bench --site cycle.local run-tests --app cycle_managment
```

## License

MIT
