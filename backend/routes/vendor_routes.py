from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from backend.services.vendor_service import VendorService


def create_vendor_blueprint(vendor_service):
    """Create vendor routes blueprint"""
    vendor_bp = Blueprint("vendor", __name__, url_prefix="/vendors")

    @vendor_bp.route("", methods=["GET"])
    def list_vendors():
        """List all vendors"""
        try:
            vendors = vendor_service.list_vendors()
            return render_template("vendor/list.html", vendors=vendors)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return render_template("vendor/list.html", vendors=[])

    @vendor_bp.route("/create", methods=["GET"])
    def create_vendor_form():
        """Show vendor creation form"""
        communication_methods = ["Email", "Electronic"]
        purchasing_groups = ["Maharashtra", "Bangalore", "Chennai", "Uttar Pradesh"]
        return render_template(
            "vendor/form.html",
            communication_methods=communication_methods,
            purchasing_groups=purchasing_groups
        )

    @vendor_bp.route("/create", methods=["POST"])
    def create_vendor():
        """Create a new vendor"""
        try:
            vendor_data = {
                "vendor_name": request.form.get("vendor_name"),
                "contact_person": request.form.get("contact_person"),
                "email": request.form.get("email"),
                "phone": request.form.get("phone"),
                "address": request.form.get("address"),
                "purchasing_group": request.form.get("purchasing_group"),
                "delivery_terms": request.form.get("delivery_terms"),
                "communication_method": request.form.get("communication_method", "Email"),
                "status": request.form.get("status", "Active")
            }
            
            # Remove empty values
            vendor_data = {k: v for k, v in vendor_data.items() if v}
            
            vendor = vendor_service.create_vendor(vendor_data)
            flash(f"Vendor '{vendor.vendor_name}' created successfully!", "success")
            return redirect(url_for("vendor.list_vendors"))
        except ValueError as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("vendor.create_vendor_form"))
        except Exception as e:
            flash(f"Unexpected error: {str(e)}", "danger")
            return redirect(url_for("vendor.create_vendor_form"))

    @vendor_bp.route("/<vendor_id>", methods=["GET"])
    def vendor_detail(vendor_id):
        """Show vendor detail"""
        try:
            vendor = vendor_service.get_vendor(vendor_id)
            return render_template("vendor/detail.html", vendor=vendor)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("vendor.list_vendors"))

    @vendor_bp.route("/<vendor_id>/edit", methods=["GET"])
    def edit_vendor_form(vendor_id):
        """Show vendor edit form"""
        try:
            vendor = vendor_service.get_vendor(vendor_id)
            communication_methods = ["Email", "Electronic"]
            purchasing_groups = ["Maharashtra", "Bangalore", "Chennai", "Uttar Pradesh"]
            return render_template(
                "vendor/form.html",
                vendor=vendor,
                communication_methods=communication_methods,
                purchasing_groups=purchasing_groups,
                is_edit=True
            )
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("vendor.list_vendors"))

    @vendor_bp.route("/<vendor_id>/edit", methods=["POST"])
    def edit_vendor(vendor_id):
        """Update vendor"""
        try:
            vendor_data = {
                "vendor_name": request.form.get("vendor_name"),
                "contact_person": request.form.get("contact_person"),
                "email": request.form.get("email"),
                "phone": request.form.get("phone"),
                "address": request.form.get("address"),
                "purchasing_group": request.form.get("purchasing_group"),
                "delivery_terms": request.form.get("delivery_terms"),
                "communication_method": request.form.get("communication_method", "Email"),
                "status": request.form.get("status", "Active")
            }
            
            # Remove empty values
            vendor_data = {k: v for k, v in vendor_data.items() if v}
            
            vendor = vendor_service.update_vendor(vendor_id, vendor_data)
            flash(f"Vendor '{vendor.vendor_name}' updated successfully!", "success")
            return redirect(url_for("vendor.vendor_detail", vendor_id=vendor_id))
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("vendor.edit_vendor_form", vendor_id=vendor_id))

    @vendor_bp.route("/<vendor_id>/delete", methods=["POST"])
    def delete_vendor(vendor_id):
        """Delete vendor"""
        try:
            vendor = vendor_service.get_vendor(vendor_id)
            vendor_name = vendor.vendor_name
            vendor_service.delete_vendor(vendor_id)
            flash(f"Vendor '{vendor_name}' deleted successfully!", "success")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("vendor.list_vendors"))

    @vendor_bp.route("/api/active", methods=["GET"])
    def get_active_vendors():
        """Get active vendors as JSON"""
        try:
            vendors = vendor_service.get_active_vendors()
            return jsonify([v.to_dict() for v in vendors])
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return vendor_bp
