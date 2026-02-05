from frappe.core.doctype.user.user import User
import frappe 
#from frappe.document import document 
from frappe.query_builder import DocType
from frappe.query_builder.functions import IfNull

class CustomUser(User):

    def validate(self):
        frappe.throw("check")
        self.set_full_name()
        self.validate_user_name()

    def set_full_name(self):
        self.full_name = " ".join(filter(None, [self.last_name, self.first_name]))
    
    def validate_username(self):
        pass






