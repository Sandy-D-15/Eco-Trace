import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy import func, case
from app.extensions import db
from app.models.waste_report import WasteReport
from app.models.collection_task import CollectionTask
from app.models.collection_evidence import CollectionEvidence
from app.models.optimized_route import OptimizedRoute
from app.models.worker_profile import WorkerProfile
from app.models.vehicle import Vehicle
from app.models.reward import RewardTransaction
from app.models.user import User

logger = logging.getLogger(__name__)


class AnalyticsService:
    """
    Computes real relational aggregations and KPI metrics for the EcoTrace
    Municipal Waste Management Dashboard with flexible date range filtering.
    """

    @staticmethod
    def parse_date_range(range_key="30d", start_date_str=None, end_date_str=None):
        """
        Parses range key or explicit ISO date bounds into timezone-aware datetimes.
        Supported keys: 'today', '7d', '30d', '90d', 'all', 'custom'.
        """
        now = datetime.now(timezone.utc)
        if range_key == "today":
            start_dt = datetime(now.year, now.month, now.day, tzinfo=timezone.utc)
            end_dt = now
        elif range_key == "7d":
            start_dt = now - timedelta(days=7)
            end_dt = now
        elif range_key == "30d":
            start_dt = now - timedelta(days=30)
            end_dt = now
        elif range_key == "90d":
            start_dt = now - timedelta(days=90)
            end_dt = now
        elif range_key == "custom" and start_date_str and end_date_str:
            try:
                start_dt = datetime.fromisoformat(start_date_str.replace("Z", "+00:00"))
                if start_dt.tzinfo is None:
                    start_dt = start_dt.replace(tzinfo=timezone.utc)
                end_dt = datetime.fromisoformat(end_date_str.replace("Z", "+00:00"))
                if end_dt.tzinfo is None:
                    end_dt = end_dt.replace(tzinfo=timezone.utc)
            except Exception as e:
                logger.warning(f"Error parsing custom dates: {e}, falling back to 30d")
                start_dt = now - timedelta(days=30)
                end_dt = now
        else:  # "all" or fallback
            start_dt = datetime(2020, 1, 1, tzinfo=timezone.utc)
            end_dt = now

        return start_dt, end_dt

    @staticmethod
    def get_overview_kpis(start_dt, end_dt):
        """
        Aggregates high-level municipal operational indicators.
        """
        # Waste Reports in period
        report_q = WasteReport.query.filter(
            WasteReport.created_at >= start_dt,
            WasteReport.created_at <= end_dt
        )
        total_reports = report_q.count()
        resolved_reports = report_q.filter(WasteReport.status.in_(["Completed", "Resolved"])).count()
        pending_reports = report_q.filter(
            WasteReport.status.in_(["Pending", "Under Review", "Approved", "Verified", "Assigned", "In Progress", "Collected"])
        ).count()
        rejected_reports = report_q.filter(WasteReport.status == "Rejected").count()

        resolution_rate = round((resolved_reports / total_reports * 100), 1) if total_reports > 0 else 0.0

        # Waste Collected (kg) from collection evidence
        evidence_sum = db.session.query(
            func.coalesce(func.sum(CollectionEvidence.collected_quantity), 0)
        ).filter(
            CollectionEvidence.submitted_at >= start_dt,
            CollectionEvidence.submitted_at <= end_dt
        ).scalar()
        total_waste_collected_kg = float(evidence_sum)

        # Average Turnaround Duration (Hours): from report creation to task completion
        completed_tasks = db.session.query(
            CollectionTask.created_at,
            CollectionTask.completed_at
        ).filter(
            CollectionTask.completed_at.isnot(None),
            CollectionTask.completed_at >= start_dt,
            CollectionTask.completed_at <= end_dt
        ).all()

        if completed_tasks:
            durations = []
            for t in completed_tasks:
                if t.completed_at and t.created_at:
                    c_end = t.completed_at if t.completed_at.tzinfo else t.completed_at.replace(tzinfo=timezone.utc)
                    c_start = t.created_at if t.created_at.tzinfo else t.created_at.replace(tzinfo=timezone.utc)
                    durations.append((c_end - c_start).total_seconds() / 3600.0)
            average_turnaround_hours = round(sum(durations) / len(durations), 1) if durations else 0.0
        else:
            average_turnaround_hours = 0.0

        # Routes and Fleet Metrics
        routes_q = OptimizedRoute.query.filter(
            OptimizedRoute.created_at >= start_dt,
            OptimizedRoute.created_at <= end_dt
        )
        total_routes_count = routes_q.count()
        total_distance_km = float(
            db.session.query(func.coalesce(func.sum(OptimizedRoute.total_distance_km), 0)).filter(
                OptimizedRoute.created_at >= start_dt,
                OptimizedRoute.created_at <= end_dt
            ).scalar()
        )

        active_workers_count = WorkerProfile.query.filter(WorkerProfile.availability_status.in_(["Available", "Assigned"])).count()
        active_vehicles_count = Vehicle.query.filter(
            Vehicle.status.in_(["Active", "In Service", "Available", "Assigned", "On Route", "On Duty"])
        ).count()

        # Rewards distributed (canonical "Earned"/"Bonus" plus legacy "earn" test tag)
        reward_points_sum = db.session.query(
            func.coalesce(func.sum(RewardTransaction.points), 0)
        ).filter(
            RewardTransaction.transaction_type.in_(["Earned", "Bonus", "earn"]),
            RewardTransaction.created_at >= start_dt,
            RewardTransaction.created_at <= end_dt
        ).scalar()
        total_reward_points_awarded = int(reward_points_sum)

        return {
            "total_reports": total_reports,
            "resolved_reports": resolved_reports,
            "pending_reports": pending_reports,
            "rejected_reports": rejected_reports,
            "resolution_rate": resolution_rate,
            "total_waste_collected_kg": round(total_waste_collected_kg, 1),
            "average_turnaround_hours": average_turnaround_hours,
            "total_routes_count": total_routes_count,
            "total_distance_km": round(total_distance_km, 1),
            "active_workers_count": active_workers_count,
            "active_vehicles_count": active_vehicles_count,
            "total_reward_points_awarded": total_reward_points_awarded,
        }

    @staticmethod
    def get_trend_data(start_dt, end_dt):
        """
        Produces daily time-series metrics formatted for Recharts line and bar graphs.
        Includes dates without reports to provide a continuous chronological curve.
        """
        # Fetch reports grouped by date
        reports = WasteReport.query.filter(
            WasteReport.created_at >= start_dt,
            WasteReport.created_at <= end_dt
        ).all()

        evidence_items = CollectionEvidence.query.filter(
            CollectionEvidence.submitted_at >= start_dt,
            CollectionEvidence.submitted_at <= end_dt
        ).all()

        # Build date buckets
        date_map = {}
        curr = datetime(start_dt.year, start_dt.month, start_dt.day, tzinfo=timezone.utc)
        target_end = datetime(end_dt.year, end_dt.month, end_dt.day, tzinfo=timezone.utc)

        # Cap max steps if date range is wide (e.g. up to 90 days)
        steps = (target_end - curr).days + 1
        if steps > 120:
            # Sample every few days or use monthly buckets
            curr = target_end - timedelta(days=90)
            steps = 91

        for i in range(max(1, steps)):
            d_str = (curr + timedelta(days=i)).strftime("%Y-%m-%d")
            date_map[d_str] = {
                "date": d_str,
                "reports_submitted": 0,
                "reports_resolved": 0,
                "waste_collected_kg": 0.0,
            }

        for r in reports:
            if r.created_at:
                d_str = r.created_at.strftime("%Y-%m-%d")
                if d_str in date_map:
                    date_map[d_str]["reports_submitted"] += 1
                    if r.status in ["Completed", "Resolved"]:
                        date_map[d_str]["reports_resolved"] += 1

        for ev in evidence_items:
            if ev.submitted_at:
                d_str = ev.submitted_at.strftime("%Y-%m-%d")
                if d_str in date_map:
                    date_map[d_str]["waste_collected_kg"] += float(ev.collected_quantity or 0)

        trend_list = sorted(list(date_map.values()), key=lambda x: x["date"])
        # Round weights
        for item in trend_list:
            item["waste_collected_kg"] = round(item["waste_collected_kg"], 1)

        return trend_list

    @staticmethod
    def get_category_breakdown(start_dt, end_dt):
        """
        Computes waste categories distribution with counts and percentages.
        """
        rows = db.session.query(
            WasteReport.waste_category,
            func.count(WasteReport.id)
        ).filter(
            WasteReport.created_at >= start_dt,
            WasteReport.created_at <= end_dt
        ).group_by(WasteReport.waste_category).all()

        total = sum(count for _, count in rows)
        breakdown = []
        for cat, count in rows:
            name = cat.capitalize() if cat else "Unclassified"
            pct = round((count / total * 100), 1) if total > 0 else 0.0
            breakdown.append({
                "category": name,
                "count": count,
                "percentage": pct,
            })
        return sorted(breakdown, key=lambda x: x["count"], reverse=True)

    @staticmethod
    def get_priority_distribution(start_dt, end_dt):
        """
        Computes priority level distribution (Low, Medium, High, Urgent/Critical).
        """
        rows = db.session.query(
            WasteReport.priority,
            func.count(WasteReport.id)
        ).filter(
            WasteReport.created_at >= start_dt,
            WasteReport.created_at <= end_dt
        ).group_by(WasteReport.priority).all()

        dist = []
        for prio, count in rows:
            name = prio.capitalize() if prio else "Normal"
            dist.append({"priority": name, "count": count})
        return sorted(dist, key=lambda x: x["count"], reverse=True)

    @staticmethod
    def get_worker_leaderboard(start_dt, end_dt, limit=10):
        """
        Ranks workers by completed assignments and collected volume.
        """
        workers = WorkerProfile.query.all()
        board = []
        for wp in workers:
            user = wp.user
            if not user:
                continue

            tasks = CollectionTask.query.filter(
                CollectionTask.assigned_worker_id == user.id,
                CollectionTask.created_at >= start_dt,
                CollectionTask.created_at <= end_dt
            ).all()

            assigned_count = len(tasks)
            completed_tasks = [t for t in tasks if t.status in ["Completed", "Collected"]]
            completed_count = len(completed_tasks)
            completion_rate = round(completed_count / assigned_count * 100, 1) if assigned_count > 0 else 0.0

            # Calculate total weight from tasks or evidence
            total_kg = sum(float(t.estimated_waste_quantity or 0) for t in completed_tasks)

            board.append({
                "worker_id": user.id,
                "worker_name": user.full_name or getattr(user, "username", None) or user.email,
                "phone": getattr(user, "phone", getattr(user, "phone_number", wp.employee_code)),
                "employee_code": wp.employee_code,
                "department": wp.department or "Municipal Operations",
                "assigned_count": assigned_count,
                "completed_count": completed_count,
                "completion_rate": completion_rate,
                "total_weight_kg": round(total_kg, 1),
                "is_available": (wp.availability_status == "Available"),
            })

        board.sort(key=lambda x: (x["completed_count"], x["total_weight_kg"]), reverse=True)
        return board[:limit]

    @staticmethod
    def get_full_dashboard_analytics(range_key="30d", start_date_str=None, end_date_str=None):
        """
        Returns full analytics payload for the Admin Analytics view.
        """
        start_dt, end_dt = AnalyticsService.parse_date_range(range_key, start_date_str, end_date_str)
        return {
            "range": range_key,
            "start_date": start_dt.isoformat(),
            "end_date": end_dt.isoformat(),
            "kpis": AnalyticsService.get_overview_kpis(start_dt, end_dt),
            "trends": AnalyticsService.get_trend_data(start_dt, end_dt),
            "categories": AnalyticsService.get_category_breakdown(start_dt, end_dt),
            "priorities": AnalyticsService.get_priority_distribution(start_dt, end_dt),
            "worker_leaderboard": AnalyticsService.get_worker_leaderboard(start_dt, end_dt),
        }
