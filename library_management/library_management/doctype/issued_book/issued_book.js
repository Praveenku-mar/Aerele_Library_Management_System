// Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
// For license information, please see license.txt


frappe.ui.form.on("Issued Book", {
	setup(frm) {
        let issued_art = [];
        let art_type ;
        frappe.db.get_single_value("Library Settings",'type')
        .then(type =>{
            art_type = type
            console.art_type
            if(art_type == "Issue"){
            frappe.call({
                method:"library_management.library_management.doctype.issued_book.issued_book.issue",
                callback:(r) => {
                    issued_art = r.message
                    console.log(r)
                } 
            })
        }
        })
        frm.set_query('article', 'table_art', () => {
            return {
                filters: {
                    name : ['in',issued_art]
                }
            }
        })
	},
    before_save(frm) {
        if (frm._confirmed) return;

        frappe.confirm(
            __('Are you sure you want to save this document?'),
            () => {
                frm._confirmed = true;
                frm.save();
            },
            () => {
                frappe.validated = false;
            }
        );
        frappe.validated = false;
    },
    after_save(frm){
        frm._confirmed = false;
    },
    first_name(frm){
        set_full_name(frm);
    },
    last_name(frm){
        set_full_name(frm);
    }
});

function set_full_name(frm){
    const first = frm.doc.first_name || "";
    const last = frm.doc.last_name || "";
    frm.set_value("full_name",`${first} ${last}`.trim())
}


