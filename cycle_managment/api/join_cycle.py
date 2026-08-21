# Copyright (c) 2026, Nada and contributors
# For license information, please see license.txt

"""Whitelisted API for requesting a seat in a Gameya cycle."""

import frappe
from frappe import _
from frappe.utils import cint


@frappe.whitelist()
def join_cycle(cycle: str, person: str, seat_number: int | str = 4) -> dict:
	"""Create a join request for a person on a cycle.

	``seat_number`` defaults to 4. Any other seat is accepted if it exists
	and is free.

	Validations (enforced on Cycle.save):
	- The cycle and person must exist.
	- The seat must exist (1 .. total_seats).
	- One person per seat (Pending/Approved requests occupy the seat).
	- No duplicate active request for the same person in the same cycle.

	Args:
		cycle: Cycle name / cycle_code.
		person: Person name / national_id.
		seat_number: Seat to request. Defaults to 4.

	Returns:
		dict: Created request details.

	Raises:
		frappe.ValidationError: If a business rule is violated.
		frappe.DoesNotExistError: If the cycle or person does not exist.
	"""
	if not cycle:
		frappe.throw(_("Cycle is required."))
	if not person:
		frappe.throw(_("Person is required."))

	seat_number = cint(seat_number) or 4

	if not frappe.db.exists("Cycle", cycle):
		frappe.throw(_("Cycle {0} was not found.").format(cycle), frappe.DoesNotExistError)
	if not frappe.db.exists("Person", person):
		frappe.throw(_("Person {0} was not found.").format(person), frappe.DoesNotExistError)

	cycle_doc = frappe.get_doc("Cycle", cycle)
	row = cycle_doc.add_join_request(person=person, seat_number=seat_number)
	cycle_doc.save()

	return {
		"ok": True,
		"message": _("Join request created for seat {0}.").format(seat_number),
		"cycle": cycle_doc.name,
		"person": person,
		"person_full_name": row.person_full_name,
		"seat_number": cint(row.seat_number),
		"status": row.status,
		"request_date": row.request_date,
		"join_request_count": cycle_doc.join_request_count,
	}
