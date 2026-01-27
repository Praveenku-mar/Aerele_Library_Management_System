# Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Article(Document):
	def validate(self):
		self.available_quantity = self.total_number_of_books_available - self.issued_quantity
		if self.available_quantity != 0:
			self.status = "Available"


		
