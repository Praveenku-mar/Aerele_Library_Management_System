// Copyright (c) 2026, Praveenkumar Dhanasekar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Library Membership", {
    refresh(frm) {
        if (frm.doc.docstatus != 1) {
            frm.add_custom_button(("Make Payment"), () => {
                // if(frm.doc.docstatus === 1){
                //     frm.remove_custom_button("Make Payment", "Actions");
                // }
                if (frm.is_new()) {
                    frappe.msgprint({
                        title: "Not Allowed",
                        message: "First save the membership then make the payment",
                        indicator: "red"
                    });
                    return;

                }
                if (!frm.doc.payment_id) {
                    frappe.new_doc("Payment Entry",
                        {
                            member_id: frm.doc.name,
                        });
                }
                else {
                    frappe.msgprint("Payment already linked");
                }

            });
        }
        frm.add_custom_button(("Generate Invoice"), () => {
            frappe.call({
                method: "library_management.library_management.doctype.library_member.library_member.generate_invoice",
                args: {
                    membership: frm.doc.library_member
                }
            })
        })
    }
});

