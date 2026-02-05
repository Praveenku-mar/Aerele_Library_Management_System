# Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.pdf import get_pdf
from frappe.utils.file_manager import save_file


class LibraryMember(Document):
	def validate(self):
		self.full_name = (self.first_name + " " + self.last_name)


@frappe.whitelist()
def send_mail(member_id,membership_name):
	
	email = frappe.db.get_value("Library Member",member_id,"email")
	member = frappe.db.get_value("Library Membership",membership_name,["to_date","library_member","membership_type"],as_dict=True)
	msg=f"""
        <p>Dear <b>{member.library_member}</b>,</p>
		<br>

        <p>Your subscription has been <b>activated</b> and is valid until
        <b>{member.to_date}</b>.</p>

		<br>

        <p>Thank you.</p>
    """
	frappe.sendmail(recipients=email, subject='Membership Activation Report', message=msg,now=True)

@frappe.whitelist()
def generate_invoice(membership):	
	member = frappe.get_doc("Library Member", membership)	
	html = f"""
	<h1>Invoice from Library</h1>
	<p>Dear <b>{member.first_name}</b></p>
	<p>Membership Type: member.membership_type</p>
	<p>Valid Till: member.to_date</p>
	"""	
	pdf = get_pdf(html)
	
	frappe.sendmail(
	    recipients=["22bad098@gmail.com"],
	    subject="Library Invoice",
	    message="Please find your invoice attached.",
		attachments=[{
        "fname": "Invoice.pdf",
        "fcontent": pdf
    }],
		now = True
	)
