import frappe
from frappe.model.document import Document
from frappe.model.docstatus import DocStatus
from frappe.utils import add_days, date_diff, getdate


class LibraryTransaction(Document):
    def set_return_count(self):
            return_count = sum(
                row.returned_quantity 
                for row in self.article_tab
            )
            self.no_of_books_return = return_count

    def validate(self):
        frappe.log_error("Validate")
        count = 0
        if self.type == "Issue":
            if len(self.article_tab) == 0:
                frappe.throw("Add atleast one book.")
            for article in self.article_tab:
                count += article.issue_quantity
            self.no_of_books_issue = count
        else:
            self.validate_return_book()
            self.set_return_count()                              

    def before_save(self):
        if self.type == "Issue":
            membership = frappe.db.get_value("Library Membership",
                    {
                        "library_member":self.library_member,
                    },'membership_type'
            )
            if membership == "Silver":
                self.set_due_date(15)
            elif membership== "Gold":
                self.set_due_date(20)
            else:
                self.set_due_date(30)


    def before_submit(self):
        if self.type == "Issue":
            self.validate_membership()
            self.validate_maximu_limit()
            self.validate_issue()

        elif self.type == "Return":
            self.validate_return()

    def on_submit(self):
        frappe.log_error("On submit")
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
        
        for articles in self.article_tab:
            self.stock_update(articles.article)
            # article = frappe.get_doc("Article",articles.article)
            # article.issued_quantity += articles.issue_quantity
            # article.available_quantity -= articles.issue_quantity

            # # article.status = "Issued" if article.available_quantity == 0 else "Available"
            # article.save()


        frappe.msgprint(
            f"Issued successfully."
        )

    def validate_issue(self):
        # article = frappe.get_doc("Article", self.article)
        for article in self.article_tab:

            if article.issue_quantity == 0:
                frappe.throw(f"{article.article}, Issue quantity must be greater than zero")

            if article.available_copies < article.issue_quantity:
                frappe.throw(
                f"{article.article}, Only {article.available_copies} copies are available"
                )

    def rollback_issue(self):
        if self.issued_transaction_link != None:
            frappe.throw("Already some books are returned, so this record not allowed to cancel or delete")

        for articles in self.article_tab:
            self.stock_update(articles.article)
            # article = frappe.get_doc("Article",articles.article)

            # article.available_quantity += articles.issue_quantity
            # article.issued_quantity -= articles.issue_quantity

            # # article.status = (
            # #     "Available" if article.available_quantity == 0 else "Issued"
            # # )
            # article.save()

    # Book Return
    def process_return(self):

        issue_count= 0
        return_count = 0
        for articles in self.article_tab:
            issue_count += articles.issue_quantity
            return_count += articles.returned_quantity
            self.stock_update(articles.article)
            # article = frappe.get_doc("Article", articles.article)
            

            # article.available_quantity += articles.returned_quantity
            # article.issued_quantity -= articles.returned_quantity

            # article.status = (
            #     "Available" if article.available_quantity != 0 else "Issued"
            # )
            # article.save()
        if issue_count == return_count:
            self.is_returned = 1
        elif issue_count != return_count:
            self.particially_return = 1


        frappe.msgprint(
            f"Books returned successfully"
            )

    def validate_return(self):
        parents = self.collect_parent()
        frappe.log_error("11111111111",parents)
        if not self.date:
            frappe.throw("Returned date is required")
        
        for articles in self.article_tab:

            # if articles.returned_quantity <= 0:
            #     frappe.throw(f"{articles.article}, Return quantity must be greater than zero")

            if articles.issue_quantity < articles.returned_quantity:
                frappe.throw(f"{articles.article}, Cannot return more books than issued")
        for parent in parents:

            #self.stock_update_after_return(parent)
            frappe.db.set_value("Library Transaction",parent,"issued_transaction_link",self.name)

        
    def rollback_return(self):
        for articles in self.article_tab:
            self.stock_update(articles.article)
            # article = frappe.get_doc("Article", articles.name)

            # article.available_quantity += articles.issue_quantity
            # article.issued_quantity -= articles.issue_quantity

            # # article.status = (
            # #     "Available" if article.available_quantity != 0 else "Issued"
            # # )
            # article.save()

    # Penalty Calculation
    def penalty_calculation(self):
        transaction = frappe.get_doc(
            "Library Transaction",
            {
                "library_member":self.library_member,
                "type":"Issue",
            }
        )

        returned_date = getdate(self.date)   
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

    def validate_return_book(self):
        issued_books = self.collect_issued_book()
        returned_books = self.collect_returned_books()
        books_details = self.issued_returned_books(returned_books,issued_books)
        if len(books_details) == 0:
            frappe.msgprint("No issued books, Thankyou")
        
        returned = {
            row.article : row.returned_quantity
            for row in self.article_tab
        }
        self.set("article_tab",[])
        
        for books in books_details:
            row = self.append("article_tab")
            available_copy = frappe.db.get_value("Article",{
                "article_name" : books["article"]
            },
            "available_quantity")
            row.article = books["article"]
            row.available_copies = available_copy
            row.issue_quantity = books["quantity"]   
            row.returned_quantity = returned.get(books["article"],0) 

    def collect_parent(self):
        parents = frappe.get_all(
            "Issued Books",
            filters={
                "parenttype": "Library Transaction",
                "parentfield": "article_tab",
                "parent": ["in", frappe.get_all(
                    "Library Transaction",
                    filters={
                        "docstatus": 1,
                        "type": "Issue",
                        "library_member": self.library_member
                    },
                    pluck="name"
                )]
            },
            pluck="parent",
            distinct=True
        )

        return parents

    def collect_issued_book(self):
        issued_books = frappe.get_all(
            "Issued Books",
            filters={
                "parenttype": "Library Transaction",
                "parentfield": "article_tab",
                "parent": ["in", frappe.get_all(
                    "Library Transaction",
                    filters={
                        "docstatus": 1,
                        "type": "Issue",
                        "library_member": self.library_member
                    },
                    pluck="name"
                )]
            },
            fields=["parent","article", "issue_quantity"]
        )

        result = {}

        for row in issued_books:
            article = row["article"]
            qty = row["issue_quantity"]

            if article in result:
                result[article] += qty
            else:
                result[article] = qty

        final_list = [
            {"article": article, "quantity": qty}
            for article, qty in result.items()
        ]

        print(final_list)
        return final_list
    

    def collect_returned_books(self):
        returned_books = frappe.get_all(
            "Issued Books",
            filters={
                "parenttype": "Library Transaction",
                "parentfield": "article_tab",
                "parent": ["in", frappe.get_all(
                    "Library Transaction",
                    filters={
                        "docstatus": 1,
                        "type": "Return",
                        "library_member": self.library_member
                    },
                    pluck="name"
                )]
            },
            fields=["article", "returned_quantity"]
        )

        result = {}

        for row in returned_books:
            article = row["article"]
            qty = row["returned_quantity"]

            if article in result:
                result[article] += qty
            else:
                result[article] = qty

        final_list = [
            {"article": article, "quantity": qty}
            for article, qty in result.items()
        ]

        print(final_list)

        return final_list
    
    def issued_returned_books(self, returned_books, issued_books):
        # frappe.log_error("55555555555555")
        result = {}

        # Step 1: Add issued quantities
        for row in issued_books:
            article = row["article"]
            qty = row["quantity"]

            result[article] = result.get(article, 0) + qty

        # Step 2: Subtract returned quantities
        for row in returned_books:
            article = row["article"]
            qty = row["quantity"]

            result[article] = result.get(article, 0) - qty


        # Step 3: Convert to list format
        final_list = [
            {"article": article, "quantity": qty}
            for article, qty in result.items()
            if qty > 0
        ]
        frappe.log_error("6666666666",final_list)
        return final_list

    def stock_update(self,article_name):
        total_books = frappe.db.get_value("Article",article_name,"total_number_of_books_available")
        issued_books = frappe.db.sql("""
            SELECT sum(issue_quantity) FROM `tabIssued Books` WHERE article = %s AND 
            parenttype = 'Library Transaction' AND
            parent IN (SELECT name from `tabLibrary Transaction` 
                        WHERE docstatus=1 AND type='Issue')
                                     """,article_name)[0][0] or 0
        
        returned_books = frappe.db.sql("""
            SELECT sum(returned_quantity) FROM `tabIssued Books` WHERE article = %s AND 
            parenttype = 'Library Transaction' AND
            parent IN (SELECT name from `tabLibrary Transaction` 
                        WHERE docstatus=1 AND type='Return')
                                     """,article_name)[0][0] or 0
        
        active_issued = issued_books - returned_books
        available = total_books - active_issued

        frappe.db.set_value("Article",article_name,{
            "issued_quantity":active_issued,
            "available_quantity":available
        })

    # def stock_update_after_return(self,parents):
    #     for parent in parents:
    #         library = frappe.get_value("Library Transaction",parent,"article_tab")
    #         frappe.log_error("1111111",library)

        

