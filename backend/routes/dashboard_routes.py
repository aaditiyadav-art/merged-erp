from flask import Blueprint, render_template, request, flash, redirect, url_for
from datetime import datetime


def create_dashboard_blueprint(po_service, vendor_service, po_history_service):
    """Create dashboard routes blueprint"""
    dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/")

    @dashboard_bp.route("", methods=["GET"])
    def index():
        """Dashboard home page"""
        try:
            # Get statistics
            all_pos = po_service.list_pos()
            vendors = vendor_service.list_vendors()
            
            stats = {
                "total_pos": len(all_pos),
                "total_vendors": len(vendors),
                "approved_pos": len([p for p in all_pos if p.approval_status == "APPROVED"]),
                "pending_approvals": len(po_service.approval_repo.get_pending_approvals()),
                "submitted_pos": len([p for p in all_pos if p.submitted_at]),
                "active_vendors": len([v for v in vendors if v.status == "Active"])
            }
            
            # Get recent POs
            recent_pos = sorted(all_pos, key=lambda p: p.created_at, reverse=True)[:5]
            
            return render_template("dashboard.html", stats=stats, recent_pos=recent_pos, vendors=vendors)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return render_template("dashboard.html", stats={}, recent_pos=[], vendors=[])

    @dashboard_bp.route("/timeline", methods=["GET"])
    def view_timeline():
        """View full timeline with filters"""
        try:
            vendor_id = request.args.get("vendor_id")
            start_date_str = request.args.get("start_date")
            end_date_str = request.args.get("end_date")
            
            vendors = vendor_service.list_vendors()
            events = []
            
            if start_date_str and end_date_str:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
                end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
                events = po_history_service.get_timeline_by_date_range(start_date, end_date, vendor_id)
            elif vendor_id:
                events = po_history_service.get_timeline_by_vendor(vendor_id)
            else:
                # Get all events sorted by date
                all_events = po_history_service.history_repo.get_all()
                for event in sorted(all_events, key=lambda e: e.created_at, reverse=True):
                    po = po_service.po_repo.get_by_id(event.po_id)
                    vendor = vendor_service.vendor_repo.get_by_id(po.vendor_id)
                    event_dict = event.to_dict()
                    event_dict["po_number"] = po.po_number
                    event_dict["vendor_name"] = vendor.vendor_name
                    events.append(event_dict)
            
            return render_template("timeline.html", events=events, vendors=vendors)
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return render_template("timeline.html", events=[], vendors=[])

    return dashboard_bp
