# import frappe
# from frappe.model.document import Document
# from frappe.model.docstatus import DocStatus
# from frappe.utils import add_days
# from frappe.utils import date_diff, getdate




# class LibraryTransaction(Document):
#     def before_save(self):
#         self.due_date()
#         #self.validate_membership_date()


#     def before_submit(self):
#         if self.type == "Issue":
#             self.validate_issue()
#             self.validate_maximum_limit()
#             # set the article status to be Issued
#             article = frappe.get_doc("Article", self.article)
#             article.status = "Issued"
#             article.save()

#         elif self.type == "Return":
#             self.validate_return()
#             # set the article status to be Available
#             article = frappe.get_doc("Article", self.article)
#             article.status = "Available"
#             self.penalty_calculation()
#             article.save()
    
#     def on_cancel(self):
#         if self.type == "Issue":
#             self.validate_return()

#         if self.type == "Return":
#             self.validate_issue()

    
#     def validate_issue(self):
#         self.validate_membership()
#         article = frappe.get_doc("Article", self.article)
#         books_available = article.total_number_of_books_available
#         books_issue = self.no_of_books_issue

#         if books_available < books_issue:
#             frappe.throw(f"Only {books_available} are Available!!")
#         else :
#             article.available_quantity -= books_issue
#             article.issued_quantity += books_issue
#             frappe.msgprint(f"{article.article_name}: {books_issue} copy issued successfully")
            
#         if article.issued_quantity == books_available:
#             article.status = "Issued"
            
#         # article cannot be issued if it is already issued
#         #if article.status == "Issued" and books_available == 0:
#         if books_available == 0 and article.status == "Issued":
#             frappe.throw("Article is already issued by another member")

#         if self.return_date > self.membership_end_date:
#             self.return_date = self.membership_end_date
#         article.save()


#     def validate_return(self):
#         article = frappe.get_doc("Article", self.article)
#         # article cannot be returned if it is not issued first
#         books_avaliable = article.total_number_of_books_available
#         books_return = self.no_of_books_issue

#         #if article.status == "Available":
#         if books_avaliable == 0 and article.status == "Available":
#             frappe.throw("Article cannot be returned without being issued first")
#         else :
#             article.available_quantity += books_return  
#             article.issued_quantity -= books_return
#             frappe.msgprint(f"{article.article_name}: {books_return} copy returned successfully")
#         article.save()

#     def validate_maximum_limit(self):
#         max_articles = frappe.db.get_single_value("Library Settings", "maximum_number_of_issued_articles")
#         count = frappe.db.count(
#             "Library Transaction",
#             {
#                 "library_member": self.library_member,
#                 "type": "Issue",
#                 "docstatus": DocStatus.submitted(),
#             },
#         )
#         if count >= max_articles:
#             frappe.throw("Maximum limit reached for issuing articles")

#     def validate_membership(self):
#         # check if a valid membership exist for this library member
#         valid_membership = frappe.db.exists(
#             "Library Membership",
#             {
#                 "library_member": self.library_member,
#                 "docstatus": DocStatus.submitted(),
#                 "from_date": ("<", self.date),
#                 "to_date": (">", self.date),
#             },
#         )
#         if not valid_membership:
#             frappe.throw("The member does not have a valid membership")

#     def due_date(self):
#         if self.date:
#             self.return_date = add_days(self.date, 15)
#         else :
#             frappe.throw("Please select the book issue date first!!")

#         membership_to_date = frappe.get_value(
#             "Library Membership",{
#                 "library_member":self.library_member},
#                 "to_date"
#         )

#         self.membership_end_date = membership_to_date
#         if not membership_to_date:
#             frappe.throm(f"{self.library_member} is not in the list!!")

#     def penalty_calculation(self):
#         due_date = self.return_date
#         returned_date = self.date
#         if not due_date or not returned_date:
#             return
#         if returned_date <= due_date:
#             return
#         late_days = date_diff(returned_date, due_date)
        
#         membership = frappe.get_value(
#             "Library Membership",{
#                 "library_member":self.library_member
#             },["name","total_fine_amount"]
#         )

#         total_fine = (membership.total_fine_amount or 0) + (late_days * 10)

#         frappe.db.set_value(
#             "Library Membership",
#             membership.name,
#             "total_fine_amount",
#             total_fine,
#             as_dict=True,
#         )


import frappe
from frappe.model.document import Document
from frappe.model.docstatus import DocStatus
from frappe.utils import add_days, date_diff, getdate


class LibraryTransaction(Document):

    def before_save(self):
        if self.type == "Issue":
            membership = frappe.get_doc("Library Membership",
                    {
                        "library_member":self.library_member,
                    }
            )
            if membership.membership_type == "Silver":
                self.set_due_date(15)
            elif membership.membership_type == "Gold":
                self.set_due_date(20)
            elif membership.membership_type == "Diamond":
                self.set_due_date(30)



    def before_submit(self):
        if self.type == "Issue":
            self.validate_membership()
            self.validate_maximu_limit()
            self.validate_issue()

        elif self.type == "Return":
            self.validate_return()

    def on_submit(self):
        if self.type == "Issue":
            self.process_issue()

        elif self.type == "Return":
            self.process_return()
            self.penalty_calculation()

    def on_cancel(self):
        if self.type == "Issue":
            self.rollback_issue()

        elif self.type == "Return":
            self.rollback_return()

    # Set Due Date for book issue

    def set_due_date(self,days):
        frappe.log_error("1111")
        if not self.date:
            frappe.throw("Please select the book issue date first")

        self.return_date = getdate(add_days(self.date, days))

        membership_to_date = frappe.get_value(
            "Library Membership",
            {"library_member": self.library_member},
            "to_date"
        )

        if not membership_to_date:
            frappe.throw(f"{self.library_member} has no active membership")

        membership_to_date = getdate(membership_to_date)

        self.membership_end_date = membership_to_date

        if self.return_date > membership_to_date:
            self.return_date = membership_to_date



    def validate_membership(self):
        membership = frappe.db.exists(
            "Library Membership",
            {
                "library_member": self.library_member,
                "docstatus": DocStatus.submitted(),
                "from_date": ("<=", self.date),
                "to_date": (">=", self.date),
            },
        )

        if not membership:
            frappe.throw(
                "The member does not have a valid membership, Please buy the membership to access library."
            )

    def validate_maximu_limit(self):
        max_article = frappe.get_single_value(
            "Library Settings", "maximum_number_of_issued_articles"
        )

        issued_count = frappe.db.count(
            "Library Transaction",
            {
                "library_member": self.library_member,
                "type": "Issue",
                "docstatus": DocStatus.submitted(),
            },
        )

        issued_quantity = self.no_of_books_issue

        if max_article < issued_quantity or max_article <= issued_count:
            frappe.throw("Maximum issue limit reached")

    # Book Issue
    def process_issue(self):
        article = frappe.get_doc("Article", self.article)

        article.issued_quantity += self.no_of_books_issue
        article.available_quantity -= self.no_of_books_issue

        article.status = "Issued" if article.available_quantity == 0 else "Available"
        article.save()


        frappe.msgprint(
            f"{self.article}, {self.no_of_books_issue} copies issued successfully."
        )

    def validate_issue(self):
        article = frappe.get_doc("Article", self.article)

        if self.no_of_books_issue <= 0:
            frappe.throw("Issue quantity must be greater than zero")

        if article.available_quantity < self.no_of_books_issue:
            frappe.throw(
                f"Only {article.available_quantity} copies are available"
            )

    def rollback_issue(self):
        article = frappe.get_doc("Article", self.article)

        article.available_quantity += self.no_of_books_issue
        article.issued_quantity -= self.no_of_books_issue

        article.status = (
            "Available" if article.issued_quantity == 0 else "Issued"
        )
        article.save()

    # Book Return
    def process_return(self):
        article = frappe.get_doc("Article", self.article)

        article.available_quantity += self.no_of_books_issue
        article.issued_quantity -= self.no_of_books_issue

        article.status = (
            "Available" if article.issued_quantity == 0 else "Issued"
        )
        article.save()

        frappe.msgprint(
            f"{self.article}, {self.no_of_books_issue} copies returned successfully"
        )

    def validate_return(self):
        article = frappe.get_doc("Article", self.article)

        if self.no_of_books_issue <= 0:
            frappe.throw("Return quantity must be greater than zero")

        if article.issued_quantity < self.no_of_books_issue:
            frappe.throw("Cannot return more books than issued")

        if not self.date:
            frappe.throw("Returned date is required")

    def rollback_return(self):
        article = frappe.get_doc("Article", self.article)

        article.available_quantity += self.no_of_books_issue
        article.issued_quantity -= self.no_of_books_issue

        article.status = (
            "Available" if article.issued_quantity == 0 else "Issued"
        )
        article.save()

    # Penalty Calculation
    def penalty_calculation(self):
        transaction = frappe.get_doc(
            "Library Transaction",
            {
                "library_member":self.library_member,
                "type":"Issue",
            }
        )

        returned_date = getdate(self.date)   # ← THIS IS THE FIX
        due_date = getdate(transaction.return_date)

        if not returned_date or not due_date:
            return

        if returned_date <= due_date:
            return

        late_days = date_diff(returned_date, due_date)

        member= frappe.get_value(
            "Library Member",
            {"first_name": self.library_member},
            ["name", "fine_amount"],
            as_dict=True,
        )

        if not member:
            frappe.throw("Membership not found")

        total_fine = (member.fine_amount or 0) + (late_days * 10)

        frappe.db.set_value(
            "Library Member",
            member.name,
            "fine_amount",
            total_fine,
        )


        #membership.save()
