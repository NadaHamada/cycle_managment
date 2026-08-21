# Copyright (c) 2026, Nada and contributors
# For license information, please see license.txt

"""Script Report: one row per cycle member with seat and status."""

import frappe
from frappe import _


def execute(filters=None):
	"""Return columns and rows for the Cycle Overview report."""
	filters = filters or {}
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": _("Cycle"), "fieldname": "cycle", "fieldtype": "Link", "options": "Cycle", "width": 140},
		{"label": _("Cycle Code"), "fieldname": "cycle_code", "fieldtype": "Data", "width": 120},
		{"label": _("Start Date"), "fieldname": "start_date", "fieldtype": "Date", "width": 110},
		{"label": _("Duration"), "fieldname": "duration", "fieldtype": "Int", "width": 90},
		{"label": _("Seat"), "fieldname": "seat_number", "fieldtype": "Int", "width": 70},
		{"label": _("Person"), "fieldname": "person", "fieldtype": "Link", "options": "Person", "width": 140},
		{
			"label": _("Person Name"),
			"fieldname": "person_full_name",
			"fieldtype": "Data",
			"width": 160,
		},
		{"label": _("Phone"), "fieldname": "person_phone", "fieldtype": "Data", "width": 120},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{"label": _("Request Date"), "fieldname": "request_date", "fieldtype": "Datetime", "width": 160},
	]


def get_data(filters):
	values = {}
	row_filters = []

	if filters.get("cycle"):
		row_filters.append("c.name = %(cycle)s")
		values["cycle"] = filters["cycle"]

	if filters.get("status"):
		row_filters.append("jr.status = %(status)s")
		values["status"] = filters["status"]

	where_clause = f"WHERE {' AND '.join(row_filters)}" if row_filters else ""

	return frappe.db.sql(
		f"""
		SELECT
			c.name AS cycle,
			c.cycle_code,
			c.start_date,
			c.duration,
			jr.seat_number,
			jr.person,
			jr.person_full_name,
			jr.person_phone,
			jr.status,
			jr.request_date
		FROM `tabCycle` c
		INNER JOIN `tabJoin Request` jr
			ON jr.parent = c.name AND jr.parenttype = 'Cycle'
		{where_clause}
		ORDER BY c.cycle_code, jr.seat_number
		""",
		values,
		as_dict=True,
	)
