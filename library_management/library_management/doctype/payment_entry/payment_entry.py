# Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class PaymentEntry(Document):
	def before_cancel(self):
		
		frappe.log_error("Aaaaaa")
		frappe.db.set_value(
            "Library Membership",self.member_id,"payment_id",None
        )
		frappe.db.set_value(
			"Payment Entry",self.name,"member_id",None
		)
		
	def on_submit(self):
		membership = frappe.get_doc("Library Membership",self.member_id)
		if membership.docstatus == 0:
			membership.submit()
