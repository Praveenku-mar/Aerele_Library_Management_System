// Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
// For license information, please see license.txt

frappe.query_reports["Library Transaction Summary"] = {
	"filters": [
		{
			fieldname:"library_member",
			fieldtype:"Link",
			label:"Library Member",
			options:"Library Member"
		},
		{
			fieldname:"type",
			label:"Transaction Type",
			fieldtype:"Select",
			options:[" ","Issue","Return"]
		},
		{
			fieldname:"article",
			label:"article",
			fieldtype:"Link",
			options:"Article"
		}
	]
};
