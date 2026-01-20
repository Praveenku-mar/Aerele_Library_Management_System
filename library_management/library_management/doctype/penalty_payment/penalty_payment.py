# Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class PenaltyPayment(Document):
	
	def on_submit(self):
		self.fine_payment()
		frappe.log_error("222222")

	def fine_payment(self):
		paid_amount = self.paid_amount
		member= frappe.get_value(
            "Library Member",
            {"first_name": self.library_member},
            ["name", "fine_amount"],
            as_dict=True,
        )

		if not member:
			frappe.throw("Library Membership not found")

		if paid_amount > member.fine_amount:
			frappe.throw("Paid amount cannot be greater than fine amount")

		remaining = member.fine_amount - paid_amount
		frappe.db.set_value(
            "Library Member",
            member.name,
            "fine_amount",
            remaining,
        )


		if remaining == 0:
			frappe.msgprint(f"{self.library_member} : Fine amount fully paid",
				   indicator = "green")
		else:
			frappe.msgprint(f"{self.library_member} :Remaining fine amount is {remaining}",
				   indicator ="orange")
