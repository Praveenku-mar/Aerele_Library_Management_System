# Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _

class IssuedBook(Document):
	pass


@frappe.whitelist(allow_guest="True")
def issue():
	issue = frappe.get_all("Library Transaction",filters={"type":"Issue"},pluck='name')
	issued_book=[]
	for row in issue:
		book = frappe.get_doc("Library Transaction",row)
		for art in book.article_tab:
			if art not in issued_book :
				issued_book.append(art.article)
	return issued_book 




@frappe.whitelist(allow_guest = True)
def my_function():

	return frappe.db.get_value("Library Transaction","LT-0176",'article_tab[1].article')
    # message = _("continue")  # Will be replaced with "إستكمال" for Arabic users

	# return message
