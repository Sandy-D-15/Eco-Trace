from app.models.user import User
from app.models.waste_report import WasteReport
from app.models.waste_media import WasteMedia
from app.models.ai_prediction import AIPrediction
from app.models.duplicate_report_match import DuplicateReportMatch
from app.models.vehicle import Vehicle
from app.models.collection_task import CollectionTask
from app.models.report_activity import ReportActivity
from app.models.worker_profile import WorkerProfile
from app.models.assignment import Assignment
from app.models.collection_evidence import CollectionEvidence
from app.models.collection_activity import CollectionActivity
from app.models.location_history import LocationHistory
from app.models.optimized_route import OptimizedRoute, OptimizedRouteStop
from app.models.qr_code import QRCode, QRVerification
from app.models.reward import RewardAccount, RewardTransaction
from app.models.notification import Notification

__all__ = [
    "User",
    "WasteReport",
    "WasteMedia",
    "AIPrediction",
    "DuplicateReportMatch",
    "Vehicle",
    "CollectionTask",
    "ReportActivity",
    "WorkerProfile",
    "Assignment",
    "CollectionEvidence",
    "CollectionActivity",
    "LocationHistory",
    "OptimizedRoute",
    "OptimizedRouteStop",
    "QRCode",
    "QRVerification",
    "RewardAccount",
    "RewardTransaction",
    "Notification",
]
