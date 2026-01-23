import frappe

@frappe.whitelist()
def send_mail(email):
    frappe.sendmail(
        recipients = email,
        subject = "Welcome Message",
        message = "Welcome to Aerele Technologies, Tiruppur.",
        now = True
    )

def add_books():
    article = frappe.new_doc("Article")
    article.article_name = "It begins with us"
    article.total_number_of_books_available = 10
    article.insert()
