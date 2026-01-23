frappe.ui.form.on("User",{
    refresh(frm){
        frm.add_custom_button(("Send Mail"), function(){
            frappe.msgprint("Button add successfully.")
            frappe.call({
                method : "library_management.custom.send_mail.send_mail",
                args : {
                    email : frm.doc.email
                }
            })
        })
    }
})