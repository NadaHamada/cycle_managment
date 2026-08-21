# Copyright (c) 2026, Nada and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months, cint, now_datetime

OCCUPIED_STATUSES = ("Pending", "Approved")


class Cycle(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from cycle_managment.cycle_managment.doctype.join_request.join_request import JoinRequest

		cycle_code: DF.Data
		duration: DF.Int
		end_date: DF.Date | None
		join_request_count: DF.Int
		join_requests: DF.Table[JoinRequest]
		start_date: DF.Date
		total_seats: DF.Int
	# end: auto-generated types

	def validate(self):
		"""Enforce seat rules and keep denormalized list-view fields current."""
		self.set_end_date()
		self.sync_person_details()
		self.validate_join_requests()
		self.update_join_request_count()

	def set_end_date(self):
		"""Derive the cycle end date from start date + duration in months."""
		if self.start_date and self.duration:
			self.end_date = add_months(self.start_date, cint(self.duration))
		else:
			self.end_date = None

	def update_join_request_count(self):
		"""Store how many join requests are on this cycle for the list view."""
		self.join_request_count = len(self.join_requests or [])

	def sync_person_details(self):
		"""Copy person contact fields onto each row so the form grid is self-contained."""
		for row in self.join_requests:
			if not row.person:
				continue
			person = frappe.db.get_value(
				"Person",
				row.person,
				["full_name", "phone", "email"],
				as_dict=True,
			)
			if not person:
				frappe.throw(_("Person {0} was not found.").format(row.person))
			row.person_full_name = person.full_name
			row.person_phone = person.phone
			row.person_email = person.email
			if not row.request_date:
				row.request_date = now_datetime()
			if not row.status:
				row.status = "Pending"

	def validate_join_requests(self):
		"""Apply seat-availability, existence, and duplicate-request rules."""
		if cint(self.total_seats) < 1:
			frappe.throw(_("Total Seats must be at least 1."))
		if cint(self.duration) < 1:
			frappe.throw(_("Duration must be at least 1 month."))

		occupied_seats: dict[int, str] = {}
		active_persons: dict[str, int] = {}

		for row in self.join_requests:
			seat = cint(row.seat_number)
			if seat < 1:
				frappe.throw(_("Seat Number is required for every join request."))
			if seat > cint(self.total_seats):
				frappe.throw(
					_("Seat {0} does not exist in cycle {1}. Valid seats are 1 to {2}.").format(
						seat, self.cycle_code or self.name, self.total_seats
					)
				)

			if row.status not in OCCUPIED_STATUSES:
				continue

			if seat in occupied_seats:
				frappe.throw(
					_("Seat {0} is already taken. One person is allowed per seat.").format(seat)
				)
			occupied_seats[seat] = row.person

			if row.person in active_persons:
				frappe.throw(
					_("Person {0} already has a join request in this cycle.").format(
						row.person_full_name or row.person
					)
				)
			active_persons[row.person] = seat

	def add_join_request(self, person: str, seat_number: int = 4, status: str = "Pending"):
		"""Append a join request row. Validation runs on save."""
		return self.append(
			"join_requests",
			{
				"person": person,
				"seat_number": cint(seat_number) or 4,
				"request_date": now_datetime(),
				"status": status or "Pending",
			},
		)
