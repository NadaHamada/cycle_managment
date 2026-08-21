# Copyright (c) 2026, Nada and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cstr


class Person(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		address: DF.SmallText | None
		email: DF.Data | None
		first_name: DF.Data
		full_name: DF.Data | None
		last_name: DF.Data
		national_id: DF.Data
		national_id_back: DF.AttachImage | None
		national_id_front: DF.AttachImage | None
		phone: DF.Data | None
		profile_pic: DF.AttachImage | None
	# end: auto-generated types

	def validate(self):
		"""Normalize identity fields before save."""
		self.set_full_name()
		self.national_id = cstr(self.national_id).strip()
		if not self.national_id:
			frappe.throw(_("National ID is required."))

	def set_full_name(self):
		"""Build a display name from first and last name."""
		self.full_name = " ".join(part for part in (self.first_name, self.last_name) if part).strip()
