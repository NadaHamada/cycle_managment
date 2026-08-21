// Copyright (c) 2026, Nada and contributors
// For license information, please see license.txt

frappe.ui.form.on("Join Request", {
	person(frm, cdt, cdn) {
		const row = frappe.get_doc(cdt, cdn);
		if (!row.seat_number) {
			frappe.model.set_value(cdt, cdn, "seat_number", 4);
		}
	},
});
