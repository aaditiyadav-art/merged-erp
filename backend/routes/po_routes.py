from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime


def create_po_blueprint(po_service, vendor_service, po_history_service):
    """Create purchase order routes blueprint"""
    po_bp = Blueprint("po", __name__, url_prefix="/purchase-orders")

    @po_bp.route("", methods=["GET"])
    def list_pos():
        """List all purchase orders"""
        try:
            status_filter = request.args.get("status")
            pos = po_service.list_pos(status_filter=status_filter)
            statuses = ["CREATED", "UNDER_APPROVAL", "APPROVED", "REJECTED"]
            return render_template("po/list.html", pos=pos, statuses=statuses, current_status=status_filter)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return render_template("po/list.html", pos=[], statuses=[])

    @po_bp.route("/create", methods=["GET"])
    def create_po_form():
        """Show PO creation form"""
        try:
            vendors = vendor_service.get_active_vendors()
            return render_template("po/create.html", vendors=vendors)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("po.list_pos"))

    @po_bp.route("/create", methods=["POST"])
    def create_po():
        """Create a new PO"""
        try:
            po_data = {
                "po_number": request.form.get("po_number") or None,
                "vendor_id": request.form.get("vendor_id"),
                "total_amount": float(request.form.get("total_amount")),
                "description": request.form.get("description")
            }
            
            po = po_service.create_po(po_data)
            flash(f"Purchase Order {po.po_number} created successfully!", "success")
            return redirect(url_for("po.po_detail", po_id=po.po_id))
        except ValueError as e:
            flash(f"Validation Error: {str(e)}", "danger")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.create_po_form"))

    @po_bp.route("/<po_id>", methods=["GET"])
    def po_detail(po_id):
        """Show PO detail"""
        try:
            po = po_service.get_po(po_id)
            vendor = vendor_service.get_vendor(po.vendor_id)
            approvals = po_service.approval_repo.get_by_po_id(po_id)
            return render_template("po/detail.html", po=po, vendor=vendor, approvals=approvals)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("po.list_pos"))

    @po_bp.route("/<po_id>/submit", methods=["GET"])
    def submit_po_form(po_id):
        """Show PO submission form"""
        try:
            po = po_service.get_po(po_id)
            
            # Check if PO is approved
            if po.approval_status != "APPROVED":
                flash(f"Cannot submit: PO status is {po.approval_status}. Only APPROVED POs can be submitted.", "warning")
                return redirect(url_for("po.po_detail", po_id=po_id))
            
            vendor = vendor_service.get_vendor(po.vendor_id)
            return render_template("po/submit.html", po=po, vendor=vendor)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("po.list_pos"))

    @po_bp.route("/<po_id>/submit", methods=["POST"])
    def submit_po(po_id):
        """Submit PO to vendor"""
        try:
            po = po_service.submit_po(po_id)
            flash(f"Purchase Order {po.po_number} submitted to vendor successfully!", "success")
            return redirect(url_for("po.po_timeline", po_id=po_id))
        except ValueError as e:
            flash(f"Submission Error: {str(e)}", "danger")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.submit_po_form", po_id=po_id))

    @po_bp.route("/<po_id>/timeline", methods=["GET"])
    def po_timeline(po_id):
        """Show PO timeline"""
        try:
            po = po_service.get_po(po_id)
            vendor = vendor_service.get_vendor(po.vendor_id)
            events = po_history_service.get_po_timeline(po_id)
            approvals = po_service.approval_repo.get_by_po_id(po_id)
            return render_template(
                "po/timeline.html",
                po=po,
                vendor=vendor,
                events=events,
                approvals=approvals
            )
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return redirect(url_for("po.list_pos"))

    @po_bp.route("/<po_id>/approve/<int:level>", methods=["POST"])
    def approve_po_level(po_id, level):
        """Approve PO at specific level"""
        try:
            approver_name = request.form.get("approver_name", "Approver")
            comments = request.form.get("comments", "")
            
            po_service.approve_po_level(po_id, level, approver_name, comments)
            flash(f"Approval level {level} approved successfully!", "success")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.po_detail", po_id=po_id))

    @po_bp.route("/<po_id>/reject/<int:level>", methods=["POST"])
    def reject_po_level(po_id, level):
        """Reject PO at specific level"""
        try:
            approver_name = request.form.get("approver_name", "Approver")
            comments = request.form.get("comments", "")
            
            po_service.reject_po_level(po_id, level, approver_name, comments)
            flash(f"PO rejected at level {level}.", "warning")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.po_detail", po_id=po_id))

    @po_bp.route("/<po_id>/acknowledge", methods=["POST"])
    def acknowledge_po(po_id):
        """Record vendor acknowledgement"""
        try:
            po_history_service.record_vendor_acknowledgement(po_id)
            flash("Vendor acknowledgement recorded!", "success")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.po_timeline", po_id=po_id))

    @po_bp.route("/<po_id>/ship", methods=["POST"])
    def ship_po(po_id):
        """Record shipment"""
        try:
            tracking_number = request.form.get("tracking_number")
            expected_delivery = request.form.get("expected_delivery")
            
            po_history_service.record_shipment(po_id, tracking_number, expected_delivery)
            flash("Shipment information recorded!", "success")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.po_timeline", po_id=po_id))

    @po_bp.route("/<po_id>/invoice", methods=["POST"])
    def invoice_po(po_id):
        """Record invoice"""
        try:
            invoice_number = request.form.get("invoice_number")
            amount = request.form.get("amount")
            
            po_history_service.record_invoice(po_id, invoice_number, amount)
            flash("Invoice recorded!", "success")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.po_timeline", po_id=po_id))

    @po_bp.route("/<po_id>/complete", methods=["POST"])
    def complete_po(po_id):
        """Mark PO as completed"""
        try:
            po_history_service.record_po_completion(po_id)
            flash("Purchase Order marked as completed!", "success")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("po.po_timeline", po_id=po_id))

    @po_bp.route("/api/by-vendor/<vendor_id>", methods=["GET"])
    def get_po_by_vendor(vendor_id):
        """Get POs for a vendor as JSON"""
        try:
            pos = po_service.list_pos(vendor_id=vendor_id)
            return jsonify([p.to_dict() for p in pos])
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return po_bp
