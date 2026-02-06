# Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
    filters = filters or {}

    library_member = filters.get("library_member")
    txn_type = filters.get("type")
    article = filters.get('article')

    #Member and article
    if library_member and article:
        return get_article_cols(),get_mem_art_data(library_member,article)

    #Type == return + article
    if txn_type == "Return" and article :
        return get_issue_cols(), get_type_ret_art_data(article)

    #Type == Issue + article
    if txn_type == "Issue" and article:
        return get_issue_cols(), get_type_iss_art_data(article)
    
     # Member + Issue
    if library_member and txn_type == "Issue":
        return get_lib_type_cols(), get_lib_type_data(library_member)

    # Member + Return
    if library_member and txn_type == "Return":
        return get_lib_type_return_cols(), get_lib_type_return_data(library_member)

    #Type == Issue
    if txn_type == "Issue":
        return get_issue_cols(),get_issue_data()

    #Type == Return
    if txn_type == "Return":
        return get_issue_cols(),get_ret_data()

    #Member + Type + Article
    if library_member and txn_type == "Issue" and article:
        return get_mem_iss_art_cols(),get_mem_iss_art_data(library_member,txn_type,article)
    
    #member + Type + Article
    if library_member and txn_type == "Return" and article:
        return get_mem_iss_art_cols(),get_mem_ret_art_data(library_member,txn_type,article)

   
    # Member only (Issue + Return summary)
    if library_member:
        return get_library_member_col(), get_library_member_data(library_member)
    
    #Article only (Issue and Return)
    if article:
        return get_article_cols(), get_article_data(article)

    # No filters → all data
    return get_all_cols(), get_all_data()


#For Member and article
def get_mem_art_data(library_member,article):
    iss_books = frappe.get_all(
        "Issued Books",
        filters={
            'parenttype':'Library Transaction',
            'parentfield':'article_tab',
            'article':article,
            'parent':['in', frappe.get_all(
                "Library Transaction",
                filters={
                    'docstatus':1,
                    'library_member':library_member,
                    'type':"Issue"
                },
                pluck='name'
            )]
        },
        fields=['issue_quantity']
    )

    ret_books = frappe.get_all(
        "Issued Books",
        filters={
            'parenttype':'Library Transaction',
            'parentfield':'article_tab',
            'article':article,
            'parent':['in',frappe.get_all(
                "Library Transaction",
                filters={
                    'docstatus':1,
                    'type':'Return',
                    'library_member':library_member
                },
                pluck='name'
            )]
        },
        fields=['returned_quantity']
    )

    result={}

    for book in iss_books:
        key = (article,library_member)
        result.setdefault(key,{
            'library_member':library_member,
            'article':article,
            'issued_quantity':0,
            'returned_quantity':0
        })
        result[key]['issued_quantity'] += book['issue_quantity']

    for book in ret_books:
        key = (article,library_member)
        result.setdefault(key,{
            'library_member':library_member,
            'article':article,
            'issued_quantity':0,
            'returned_quantity':0
        })
        result[key]['returned_quantity'] += book['returned_quantity']

    return list(result.values())




#for type = issue and article
def get_type_iss_art_data(article):
    books = frappe.get_all(
        "Issued Books",
        filters={
            'parenttype':'Library Transaction',
            'parentfield':'article_tab',
            'article':article,
            'parent':['in', frappe.get_all(
                "Library Transaction",
                filters={
                    'docstatus':1,
                    "type": "Issue"
                },
                pluck='name'
            )]
        },
        fields =['issue_quantity','parent']
    )

    result = {}

    for book in books:
        mem = frappe.db.get_value("Library Transaction",book['parent'],"library_member")
        key = (article, mem)
        result.setdefault(key,{
            'library_member':mem,
            'article':article,
            'quantity':0
        })
        result[key]['quantity'] += book['issue_quantity']
    return list(result.values())


#for type == Return and article
def get_type_ret_art_data(article):
    books = frappe.get_all(
        "Issued Books",
        filters={
            'parenttype':'Library Transaction',
            'parentfield':'article_tab',
            'article':article,
            'parent':['in', frappe.get_all(
                "Library Transaction",
                filters={
                    'docstatus':1,
                    'type':'Return'
                },
                pluck='name'
            )]
        },
        fields=['returned_quantity','parent']
    )

    result = {}

    for book in books:
        mem = frappe.db.get_value("Library Transaction",book['parent'],'library_member')
        key  = (mem,article)
        result.setdefault(key,{
            'library_member':mem,
            'article':article,
            'quantity':0
        })
        result[key]['quantity'] += book['returned_quantity']

    return list(result.values())

#For issue filter
def get_issue_cols():
    return[
        {
            'fieldname':'library_member',
            'fieldtype':'Data',
            'label':'Member',
            'width':200
        },
        {
            'fieldname':'article',
            'fieldtype':'Data',
            'label':'Articel',
            'width':400
        },
        {
            'fieldname':'quantity',
            'fieldtype':'Data',
            'label':'Quantity',
            'width':100
        }    
    ]

def get_issue_data():
    iss_books = frappe.get_all(
        "Issued Books",
        filters={
            "parenttype": "Library Transaction",
            "parentfield": "article_tab",
            "parent": ["in", frappe.get_all(
                "Library Transaction",
                filters={"docstatus": 1,
                "type":"Issue"
                },
                pluck="name"
            )]
        },
        fields=["article", "issue_quantity", "parent"]
    )
    result = {}
    for book in iss_books:
        mem = frappe.db.get_value("Library Transaction",book['parent'],'library_member')
        key = (book['parent'],book['article'])
        result.setdefault(key,{
            'library_member':mem,
            'article':book['article'],
            'quantity':0
        })
        result[key]['quantity'] += book['issue_quantity']

    return list(result.values())

# Return data 

def get_ret_data():
    iss_books = frappe.get_all(
        "Issued Books",
        filters={
            "parenttype": "Library Transaction",
            "parentfield": "article_tab",
            "parent": ["in", frappe.get_all(
                "Library Transaction",
                filters={"docstatus": 1,
                "type":"Return"
                },
                pluck="name"
            )]
        },
        fields=["article", "returned_quantity", "parent"]
    )
    result = {}
    for book in iss_books:
        mem = frappe.db.get_value("Library Transaction",book['parent'],'library_member')
        key = (book['parent'],book['article'])
        result.setdefault(key,{
            'library_member':mem,
            'article':book['article'],
            'quantity':book['returned_quantity']
        })
        result[key]['quantity'] += book['returned_quantity']

    return list(result.values())

#For Articles Cols 

def get_article_cols():
    return [
        {
            "fieldname":"library_member",
            "fieldtype":"Data",
            "label":"Member Name",
            "width":200
        },
        {
            "fieldname":"article",
            "fieldtype":"Data",
            "label":"Article",
            "width":400
        },
        {
            "fieldname":"issued_quantity",
            "fieldtype":"Data",
            "label":"Issued Quantity",
            "width":100
        },
        {
            "fieldname":"returned_quantity",
            "fieldtype":"Data",
            "label":"Return Quantity",
            "width":100
        }
    ]

#For articles data
def get_article_data(article):
    iss_books = frappe.get_all(
        "Issued Books",
        filters={
            "parenttype": "Library Transaction",
            "parentfield": "article_tab",
            "article": article,
            "parent": ["in", frappe.get_all(
                "Library Transaction",
                filters={"docstatus": 1,
                "type":"Issue"
                },
                pluck="name"
            )]
        },
        fields=["article", "issue_quantity", "parent"]
    )

    ret_books = frappe.get_all(
        "Issued Books",
        filters={
            "parenttype":"Library Transaction",
            "parentfield":"article_tab",
            "article":article,
            "parent":['in',frappe.get_all(
                "Library Transaction",
                filters={
                    "docstatus":1,
                    "type":"Return"
                },
                pluck='name'
            )]
        },
        fields=["article","returned_quantity","parent"]
    )

    res = {}

    for book in iss_books:
        lib_mem = frappe.db.get_value(
            "Library Transaction",
            book["parent"],
            "library_member"
        )

        key = (lib_mem, book["article"])

        res.setdefault(key, {
            "library_member": lib_mem,
            "article": book["article"],
            "issued_quantity": 0,
            "returned_quantity": 0
        })
        res[key]["issued_quantity"] += book.get("issue_quantity") or 0

    for book in ret_books:
        lib_meb = frappe.db.get_value(
            "Library Transaction",
            book['parent'],
            "library_member"
        )
        key = (lib_mem,article)
        res.setdefault(key,{
            "library_member": lib_mem,
            "article": book["article"],
            "issued_quantity": 0,
            "returned_quantity": 0
        })
        res[key]["returned_quantity"] += book.get("returned_quantity") or 0


    return list(res.values())





#For memeber and type ==Return
def get_lib_type_return_cols():
    return [
        {
            "fieldname": "article",
            "label": "Article",
            "fieldtype": "Link",
            "options": "Article",
            "width": 400
        },
        {
            "fieldname": "return_quantity",
            "label": "Return Quantity",
            "fieldtype": "Int",
            "width": 100
        }
    ]


def get_lib_type_return_data(library_member):
	return collect_returned_books(library_member)

# For member and type == Issue
def get_lib_type_cols():
	return[
		{
			"fieldname":"article",
			"fieldtype":"Data",
			"label":"Article",
			"width":200
		},
		{
			"fieldname":"quantity",
			"fieldtype":"Data",
			"label":"Issued Quantity",
			"width":100
		}
	]

def get_lib_type_data(library_member):
	return collect_issued_book(library_member)


#For all transaction
	
def get_all_cols():
	return[
		{
			"fieldname":"library_member",
			"label":"Libray Member",
			"fieldtype":"Data",
			"width":200
		},
		{
			"fieldname":"article",
			"label":"Article",
			"fieldtype":"Data",
			"width":400
		},
		{
			"fieldname":"issued_quantity",
			"label":"Issued Quantity",
			"fieldtype":"Int",
			"width":100
		},
		{
			"fieldname":"returned_quantity",
			"label":"Return Quantity",
			"fieldtype":"Int",
			"width":100
		}
	]

def get_all_data():
    transactions = frappe.get_all("Library Member",pluck='name')
    result ={}
    issued_res = {}
    return_res = {}
    for trans in transactions:
        issued_books = collect_issued_book(trans)
        returned_books = collect_returned_books(trans)

        for row in issued_books:
            key = (trans, row['article'])
            result.setdefault(key,{
                "library_member":trans,
                "article":row['article'],
                "issued_quantity":0,
                "returned_quantity":0
            })
            result[key]['issued_quantity'] += row['quantity']
        for row in returned_books:
            key = (trans,row['article'])
            result.setdefault(key,{
                "library_member":trans,
                "article":row['article'],
                "issued_quantity":0,
                "returned_quantity":0
            })
            result[key]['returned_quantity'] += row["return_quantity"]
    return (list(result.values()))
    return result


#Fro member name only 

def get_library_member_col():
	return[
		{
			"fieldname":"article",
			"label":"Article",
			"fieldtype":"Data",
			"width":400
		},
		{
			"fieldname":"quantity",
			"label":"Issued Quantity",
			"fieldtype":"Int",
			"width":100
		},
		{
			"fieldname":"return_quantity",
			"label":"Return Quantity",
			"fieldtype":"Int",
			"width":100
		}
	]

def get_library_member_data(library_member):
	issued = collect_issued_book(library_member)
	returned = collect_returned_books(library_member)

	result = {}

	# add issued quantities
	for row in issued:
		article = row["article"]
		result.setdefault(article, {
			"article": article,
			"quantity": 0,
			"return_quantity": 0
		})
		result[article]["quantity"] += row["quantity"]

	# add returned quantities
	for row in returned:
		article = row["article"]
		result.setdefault(article, {
			"article": article,
			"quantity": 0,
			"return_quantity": 0
		})
		result[article]["return_quantity"] += row["return_quantity"]

	return list(result.values())


#For Member + Type == Issue and Article
def get_mem_iss_art_cols():
    return[
        {
            "fieldname":"library_member",
            "fieldtype":"Data",
            "label":"Member",
            "width":200
        },
        {
            "fieldname":"article",
            "fieldtype":"Data",
            "label":"Article",
            "width":400
        },
        {
            "fieldname":"quantity",
            "fieldtype":"Data",
            "label":"Quantity",
            "width":100
        }
    ]



def get_mem_iss_art_data(library_member,txn_type,article):
    books = frappe.get_all(
        "Issued Books",
        filters={
            "parenttype":"Library Transaction",
            "parentfield":"article_tab",
            "article":article,
            "parent":['in',frappe.get_all(
                "Library Transaction",
                filters={
                    "docstatus":1,
                    "type" :txn_type ,
                    "library_member":library_member
                },
                pluck='name'
            )]
        },
        fields=['article','issue_quantity']
    )
    res ={}
    for book in books:
        if article in res:
            res[article] += book['issue_quantity']
        else:
            res[article] = book['issue_quantity']
    
    result = [
        {"library_member":library_member,'article':art,"quantity":qty}
        for art,qty in res.items()
    ]

    return result

#For member + type == return and article
def get_mem_ret_art_data(lib_mem,typ,art):
    books = frappe.get_all(
        'Issued Books',
        filters={
            'parenttype':"Library Transaction",
            'parentfield':'article_tab',
            'article':art,
            'parent':['in', frappe.get_all(
                "Library Transaction",
                filters={
                    "docstatus":1,
                    "type": typ,
                    "library_member":lib_mem
                },
                pluck='name'
            )]
        },
        fields=['article','returned_quantity']
    )

    res ={}
    for book in books:
        if art in res:
            book[art] += book['returned_quantity']
        else:
            book[art] = book['returned_quantity']
    
    total_qty = sum(book.get("returned_quantity") or 0 for book in books)

    return [{
        "library_member": lib_mem,
        "article": art,
        "quantity": total_qty
    }]
 


def collect_issued_book(library_member):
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
                    "library_member": library_member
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
    return final_list
    

def collect_returned_books(library_member):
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
                    "library_member": library_member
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
        {"article": article, "return_quantity": qty}
        for article, qty in result.items()
    ]
    return final_list
