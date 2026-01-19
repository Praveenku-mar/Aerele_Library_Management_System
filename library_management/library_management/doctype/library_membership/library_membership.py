from frappe.model.document import Document
from frappe.model.docstatus import DocStatus

import frappe

from datetime import date



class LibraryMembership(Document):
    # check before submitting this document
    def on_submit(self):
        payment_entry = frappe.get_doc("Payment Entry",self.payment_id)
        payment_entry.submit()
    def before_submit(self):
        if not self.payment_id :
            frappe.throw("Please select the payment details.")
        frappe.msgprint(f"Your subscription has been activated and is valid until {self.to_date}.")


    def before_save(self):
        if self.membership_type == "Silver":
            self.add_to_date(30)
        elif self.membership_type == "Gold":
            self.add_to_date(50)
        elif self.membership_type == "Diamond":
            self.add_to_date(100)

    def before_cancel(self):
        frappe.log_error("00000")

        self.remove_subscription()

    def remove_subscription(self):
        self.from_date = date.today()
        self.to_date = date.today()
        self.status = "Cancelled"
        frappe.msgprint("Your subscription has been cancelled successfully.")


    def add_to_date(self,todate):
        exists = frappe.db.exists(
            "Library Membership",
            {
                "library_member": self.library_member,
                "docstatus": DocStatus.submitted(),
                # check if the membership's end date is later than this membership's start date
                "to_date": (">", self.from_date),
            },
        )
        if exists:
            frappe.throw("There is an active membership for this member")

        self.to_date = frappe.utils.add_days(self.from_date,todate)


        # get loan period and compute to_date by adding loan_period to from_date
        # loan_period = frappe.db.get_single_value("Library Settings", "loan_period")
        # self.to_date = frappe.utils.add_days(self.from_date, loan_period or 30)
