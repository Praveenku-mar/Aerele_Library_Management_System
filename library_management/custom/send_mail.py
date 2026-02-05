import frappe
from frappe.query_builder import DocType
from frappe.query_builder.functions import Count
from pypika.terms import Case

@frappe.whitelist()
def send_mail(email):
    frappe.sendmail(
        recipients = email,
        subject = "Welcome Message",
        message = "Welcome to Aerele Technologies, Tiruppur.",
        now = True
    )

@frappe.whitelist(allow_guest = True)
def add_books():
    article = frappe.new_doc("Article")
    article.article_name = "It begins with us"
    article.total_number_of_books_available = 10
    article.insert()

@frappe.whitelist(allow_guest = True)
def get_books(book_name):
    article = frappe.get_doc("Article",book_name)
    return article

@frappe.whitelist(allow_guest = True)
def query_builder():
    # Article = frappe.qb.DocType("Article")
    # data = (frappe.qb.from_(Article).select(Article.name,Article.description).run(as_dict=True))
#     query = frappe.qb.get_query("Library Member",fields="*")
#     users = query.run(as_dict=True)
    # query = frappe.qb.get_query(
    # "User",
    # fields = ["name","email"],
    # filters={"name":"Administrator"}
    # )
    # return query.run(as_dict = True)

    total = frappe.db.count("Library Membership")
    data = frappe.get_list("Library Membership",
        fields=['name'],
        limit_page_length=10,
        limit_start=0
        )
    return {
        "total":total,
        "page_size":10,
        "data":data
    }

    #return {"Total":total}