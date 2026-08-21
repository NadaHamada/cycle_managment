# Copyright (c) 2026, Nada and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import today

from cycle_managment.api.join_cycle import join_cycle


def _make_person(national_id: str, first_name: str = "Sara", last_name: str = "Ali") -> str:
	person = frappe.get_doc(
		{
			"doctype": "Person",
			"first_name": first_name,
			"last_name": last_name,
			"national_id": national_id,
			"phone": "01011111111",
			"email": f"{first_name.lower()}.{national_id}@example.com",
			"address": "Cairo",
		}
	).insert()
	return person.name


def _make_cycle(cycle_code: str = "GAMEYA-01", total_seats: int = 10) -> str:
	cycle = frappe.get_doc(
		{
			"doctype": "Cycle",
			"cycle_code": cycle_code,
			"duration": 10,
			"start_date": today(),
			"total_seats": total_seats,
		}
	).insert()
	return cycle.name


class IntegrationTestCycle(IntegrationTestCase):
	"""Seat rules, join API, and list-view count behaviour."""

	def test_join_cycle_defaults_to_seat_4(self):
		person = _make_person("29801010000001")
		cycle = _make_cycle("GAMEYA-SEAT4")

		result = join_cycle(cycle=cycle, person=person)

		self.assertTrue(result["ok"])
		self.assertEqual(result["seat_number"], 4)
		self.assertEqual(result["status"], "Pending")
		self.assertEqual(result["join_request_count"], 1)

		cycle_doc = frappe.get_doc("Cycle", cycle)
		self.assertEqual(cycle_doc.join_request_count, 1)
		self.assertEqual(cycle_doc.join_requests[0].seat_number, 4)
		self.assertEqual(cycle_doc.join_requests[0].person, person)

	def test_one_person_per_seat(self):
		person_a = _make_person("29801010000002", "Mona")
		person_b = _make_person("29801010000003", "Laila")
		cycle = _make_cycle("GAMEYA-TAKEN")

		join_cycle(cycle=cycle, person=person_a, seat_number=4)

		with self.assertRaises(frappe.ValidationError):
			join_cycle(cycle=cycle, person=person_b, seat_number=4)

	def test_no_duplicate_person_in_same_cycle(self):
		person = _make_person("29801010000004")
		cycle = _make_cycle("GAMEYA-DUP")

		join_cycle(cycle=cycle, person=person, seat_number=4)

		with self.assertRaises(frappe.ValidationError):
			join_cycle(cycle=cycle, person=person, seat_number=5)

	def test_seat_must_exist_in_cycle(self):
		person = _make_person("29801010000005")
		cycle = _make_cycle("GAMEYA-BOUNDS", total_seats=10)

		with self.assertRaises(frappe.ValidationError):
			join_cycle(cycle=cycle, person=person, seat_number=11)

	def test_missing_person_raises(self):
		cycle = _make_cycle("GAMEYA-MISSING-PERSON")

		with self.assertRaises(frappe.DoesNotExistError):
			join_cycle(cycle=cycle, person="does-not-exist", seat_number=4)

	def test_rejected_request_frees_the_seat(self):
		person_a = _make_person("29801010000006", "Omar")
		person_b = _make_person("29801010000007", "Nour")
		cycle = _make_cycle("GAMEYA-REJECT")

		join_cycle(cycle=cycle, person=person_a, seat_number=4)
		cycle_doc = frappe.get_doc("Cycle", cycle)
		cycle_doc.join_requests[0].status = "Rejected"
		cycle_doc.save()

		result = join_cycle(cycle=cycle, person=person_b, seat_number=4)
		self.assertEqual(result["seat_number"], 4)
		self.assertEqual(result["person"], person_b)
