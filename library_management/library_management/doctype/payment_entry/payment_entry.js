// Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Payment Entry", {
	refresh(frm) {
        frm.add_custom_button(("Link Membership"), () =>{
            if(frm.is_new()){
                frappe.msgprint({
                    title : "Not Allowed",
                    message : "First save the payment and then link to membership",
                    indicator : "red"
                });
                return ;
            }

            else{
                frappe.call({
                method : "library_management.library_management.doctype.library_membership.library_membership.add_payment_id",
                args :{
                    payment_id : frm.doc.name,
                    member_id : frm.doc.member_id
                },
            })
            }
            
        });

	}
});
