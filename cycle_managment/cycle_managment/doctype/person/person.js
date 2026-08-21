// Copyright (c) 2026, Nada and contributors
// For license information, please see license.txt

frappe.ui.form.on("Person", {
	first_name(frm) {
		set_full_name(frm);
	},
	last_name(frm) {
		set_full_name(frm);
	},
});

function set_full_name(frm) {
	const full_name = [frm.doc.first_name, frm.doc.last_name].filter(Boolean).join(" ").trim();
	frm.set_value("full_name", full_name);
}
