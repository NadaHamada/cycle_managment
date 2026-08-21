# Copyright (c) 2026, Nada and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase


class IntegrationTestPerson(IntegrationTestCase):
	"""Integration tests for Person."""

	def test_full_name_is_set_on_save(self):
		person = frappe.get_doc(
			{
				"doctype": "Person",
				"first_name": "Ahmed",
				"last_name": "Hassan",
				"national_id": "29801011234567",
				"phone": "01000000000",
				"email": "ahmed.hassan@example.com",
			}
		).insert()

		self.assertEqual(person.full_name, "Ahmed Hassan")
