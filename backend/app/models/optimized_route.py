from datetime import datetime, timezone
import random
import string
from app.extensions import db


def generate_route_code():
    """Generates a human-readable unique code like ROUTE-20261109-A7B2."""
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"ROUTE-{date_str}-{suffix}"


class OptimizedRoute(db.Model):
    """
    Represents an intelligently ordered waste collection route assigned to
    a specific vehicle and worker.
    """
    __tablename__ = "optimized_routes"

    STATUSES = {"Draft", "Planned", "Assigned", "In Progress", "Completed", "Cancelled"}

    id = db.Column(db.Integer, primary_key=True)
    route_code = db.Column(
        db.String(32),
        unique=True,
        nullable=False,
        index=True,
        default=generate_route_code,
    )

    vehicle_id = db.Column(
        db.Integer,
        db.ForeignKey("vehicles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    worker_id = db.Column(
        db.Integer,
        db.ForeignKey("worker_profiles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="Planned",
        server_default="Planned",
        index=True,
    )

    # Origin coordinates (vehicle current location or central municipal depot)
    start_latitude = db.Column(db.Float, nullable=False)
    start_longitude = db.Column(db.Float, nullable=False)

    # Performance metrics
    total_distance_km = db.Column(db.Float, nullable=False, default=0.0)
    total_duration_minutes = db.Column(db.Float, nullable=False, default=0.0)
    original_distance_km = db.Column(db.Float, nullable=True)
    distance_saved_km = db.Column(db.Float, nullable=True, default=0.0)
    distance_saved_percent = db.Column(db.Float, nullable=True, default=0.0)

    # Total payload metrics
    total_waste_kg = db.Column(db.Float, nullable=True, default=0.0)

    # Method & geometry
    optimization_algorithm = db.Column(db.String(60), nullable=False, default="Nearest Neighbour + 2-Opt")
    routing_engine = db.Column(db.String(60), nullable=False, default="OSRM Driving Engine")
    geometry_geojson = db.Column(db.Text, nullable=True)  # JSON LineString of road geometry

    # Notes
    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
    )

    # Relationships
    vehicle = db.relationship("Vehicle", backref=db.backref("optimized_routes", lazy="dynamic"))
    worker = db.relationship("WorkerProfile", backref=db.backref("optimized_routes", lazy="dynamic"))
    creator = db.relationship("User", foreign_keys=[created_by])
    stops = db.relationship(
        "OptimizedRouteStop",
        backref="route",
        cascade="all, delete-orphan",
        order_by="OptimizedRouteStop.stop_order",
    )

    def to_dict(self, include_stops=True):
        data = {
            "id": self.id,
            "route_code": self.route_code,
            "vehicle_id": self.vehicle_id,
            "vehicle_registration": self.vehicle.registration_number if self.vehicle else None,
            "vehicle_type": self.vehicle.vehicle_type if self.vehicle else None,
            "vehicle_capacity_kg": self.vehicle.capacity_kg if self.vehicle else None,
            "worker_id": self.worker_id,
            "worker_name": self.worker.user.full_name if self.worker and self.worker.user else None,
            "employee_code": self.worker.employee_code if self.worker else None,
            "created_by": self.created_by,
            "creator_name": self.creator.full_name if self.creator else None,
            "status": self.status,
            "start_latitude": self.start_latitude,
            "start_longitude": self.start_longitude,
            "total_distance_km": round(self.total_distance_km, 2),
            "total_duration_minutes": round(self.total_duration_minutes, 1),
            "original_distance_km": round(self.original_distance_km, 2) if self.original_distance_km else None,
            "distance_saved_km": round(self.distance_saved_km, 2) if self.distance_saved_km else 0.0,
            "distance_saved_percent": round(self.distance_saved_percent, 1) if self.distance_saved_percent else 0.0,
            "total_waste_kg": round(self.total_waste_kg, 2) if self.total_waste_kg else 0.0,
            "optimization_algorithm": self.optimization_algorithm,
            "routing_engine": self.routing_engine,
            "geometry_geojson": self.geometry_geojson,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "stop_count": len(self.stops) if self.stops else 0,
        }
        if include_stops and self.stops:
            data["stops"] = [stop.to_dict() for stop in self.stops]
        return data


class OptimizedRouteStop(db.Model):
    """
    Represents an individual ordered collection stop within an optimized route.
    """
    __tablename__ = "optimized_route_stops"

    STATUSES = {"Pending", "Visited", "Skipped"}

    id = db.Column(db.Integer, primary_key=True)
    route_id = db.Column(
        db.Integer,
        db.ForeignKey("optimized_routes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    collection_task_id = db.Column(
        db.Integer,
        db.ForeignKey("collection_tasks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    stop_order = db.Column(db.Integer, nullable=False)  # 1-indexed (1, 2, 3...)

    # Stop geographical location
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(255), nullable=True)

    # Stop collection details
    waste_category = db.Column(db.String(50), nullable=True)
    priority = db.Column(db.String(20), nullable=False, default="Normal")
    estimated_quantity = db.Column(db.Float, nullable=True)
    quantity_unit = db.Column(db.String(20), nullable=True, default="kg")

    # Segment metrics from previous waypoint
    distance_from_prev_km = db.Column(db.Float, nullable=False, default=0.0)
    duration_from_prev_mins = db.Column(db.Float, nullable=False, default=0.0)

    # Stop execution lifecycle
    status = db.Column(
        db.String(30),
        nullable=False,
        default="Pending",
        server_default="Pending",
        index=True,
    )
    visited_at = db.Column(db.DateTime(timezone=True), nullable=True)

    # Relationships
    collection_task = db.relationship("CollectionTask", backref=db.backref("route_stops", lazy="dynamic"))

    def to_dict(self):
        report = self.collection_task.report if self.collection_task else None
        return {
            "id": self.id,
            "route_id": self.route_id,
            "collection_task_id": self.collection_task_id,
            "task_code": self.collection_task.task_code if self.collection_task else None,
            "report_code": report.report_code if report else None,
            "report_title": report.title if report else None,
            "stop_order": self.stop_order,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "address": self.address,
            "waste_category": self.waste_category,
            "priority": self.priority,
            "estimated_quantity": self.estimated_quantity,
            "quantity_unit": self.quantity_unit,
            "distance_from_prev_km": round(self.distance_from_prev_km, 2),
            "duration_from_prev_mins": round(self.duration_from_prev_mins, 1),
            "status": self.status,
            "visited_at": self.visited_at.isoformat() if self.visited_at else None,
        }

