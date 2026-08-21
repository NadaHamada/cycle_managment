// Copyright (c) 2026, Nada and contributors
// For license information, please see license.txt

frappe.query_reports["Cycle Overview"] = {
	filters: [
		{
			fieldname: "cycle",
			label: __("Cycle"),
			fieldtype: "Link",
			options: "Cycle",
		},
		{
			fieldname: "status",
			label: __("Status"),
			fieldtype: "Select",
			options: "\nPending\nApproved\nRejected",
		},
	],
};
