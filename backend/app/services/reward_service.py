from datetime import datetime, timezone
from flask import current_app
from app.extensions import db
from app.models.assignment import Assignment
from app.models.collection_evidence import CollectionEvidence
from app.models.collection_task import CollectionTask
from app.models.qr_code import QRVerification
from app.models.reward import RewardAccount, RewardTransaction
from app.models.user import User
from app.models.waste_report import WasteReport


class RewardService:
    """
    Manages resident reward points, verifiable eligibility checks,
    atomic ledger transactions, and tier progressions.
    """

    # Configurable base points per waste classification
    DEFAULT_CATEGORY_POINTS = {
        "plastic": 50,
        "metal": 60,
        "e-waste": 75,
        "hazardous": 70,
        "glass": 40,
        "paper": 30,
        "cardboard": 30,
        "organic": 25,
        "construction waste": 30,
        "mixed waste": 20,
        "mixed": 20,
        "other": 20,
        "general": 20,
    }

    # Configurable bonus points per priority level
    DEFAULT_PRIORITY_BONUS = {
        "critical": 25,
        "urgent": 25,
        "high": 15,
        "medium": 5,
        "normal": 0,
        "low": 0,
    }

    @classmethod
    def get_category_points_config(cls):
        try:
            return current_app.config.get("REWARD_CATEGORY_POINTS", cls.DEFAULT_CATEGORY_POINTS)
        except RuntimeError:
            return cls.DEFAULT_CATEGORY_POINTS

    @classmethod
    def get_priority_bonus_config(cls):
        try:
            return current_app.config.get("REWARD_PRIORITY_BONUS", cls.DEFAULT_PRIORITY_BONUS)
        except RuntimeError:
            return cls.DEFAULT_PRIORITY_BONUS

    @classmethod
    def calculate_points_for_report(cls, report):
        """
        Calculates rule-based reward points based on waste classification and priority.
        """
        cat = (report.waste_category or "general").strip().lower()
        category_map = cls.get_category_points_config()
        base_points = category_map.get(cat, 20)

        prio = (report.priority or "normal").strip().lower()
        priority_map = cls.get_priority_bonus_config()
        bonus = priority_map.get(prio, 0)

        return base_points + bonus, base_points, bonus

    @classmethod
    def get_or_create_account(cls, user_id):
        """
        Retrieves the resident's reward account, automatically provisioning
        one with initial 0 balance if it does not yet exist.
        """
        account = RewardAccount.query.filter_by(user_id=user_id).first()
        if not account:
            account = RewardAccount(
                user_id=user_id,
                points_balance=0,
                total_points_earned=0,
                total_points_redeemed=0,
                tier="Bronze",
            )
            db.session.add(account)
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()
                account = RewardAccount.query.filter_by(user_id=user_id).first()
        return account

    @classmethod
    def check_report_eligibility(cls, report_id):
        """
        Verifies that all 5 strict criteria are satisfied before points can be awarded:
        1. Report belongs to a valid resident user.
        2. Report status is not Rejected.
        3. Report or associated collection task has reached Completed / Resolved status.
        4. Associated assignment has a verified on-site QR record.
        5. Physical before/after evidence photos exist in CollectionEvidence.
        """
        report = db.session.get(WasteReport, report_id)
        if not report:
            return False, "Waste report record not found.", None, None

        if not report.resident_id:
            return False, "Report does not have an associated resident author.", None, None

        resident = db.session.get(User, report.resident_id)
        if not resident or resident.role != "resident":
            return False, "Author is not a registered resident user.", None, None

        if report.status == "Rejected":
            return False, "Rejected waste reports are ineligible for reward points.", None, None

        # Check linked task & assignment
        task = CollectionTask.query.filter_by(report_id=report.id).first()
        if not task:
            return False, "No collection task exists for this waste report.", None, None

        # Report or task must be in Completed / Resolved status
        if task.status != "Completed" and report.status not in {"Resolved", "Completed"}:
            return False, (
                f"Collection is not yet fully completed (task: '{task.status}', report: '{report.status}'). "
                "Points are awarded only after verified completion."
            ), None, None

        # Find active assignment
        assignment = Assignment.query.filter_by(collection_request_id=task.id).order_by(Assignment.id.desc()).first()
        if not assignment:
            return False, "No worker assignment found for this collection task.", None, None

        # Verify QR was validated
        qr_verification = QRVerification.query.filter_by(
            assignment_id=assignment.id,
            verification_status="Verified",
        ).first()

        if not qr_verification:
            return False, "On-site collection QR verification was not completed for this assignment.", None, None

        # Verify physical evidence exists and was not rejected
        evidence = CollectionEvidence.query.filter_by(assignment_id=assignment.id).first()
        if not evidence:
            return False, "Physical before and after collection evidence was not submitted.", None, None
        if evidence.verification_status == "Rejected":
            return False, "Collection evidence was rejected and is ineligible for reward points.", None, None

        return True, "Report is fully verified and eligible for reward points.", report, resident

    @classmethod
    def award_points_for_report(cls, report_id):
        """
        Idempotently awards points to the resident author when collection is completed and verified.
        Uses database row locking (with_for_update) and reference_key unique constraint
        to eliminate duplicate or concurrent awards.
        """
        eligible, reason, report, resident = cls.check_report_eligibility(report_id)
        if not eligible:
            return False, reason, 400

        reference_key = f"REPORT-{report.report_code}-EARN"

        # Check if already awarded (Idempotency)
        existing_tx = RewardTransaction.query.filter_by(reference_key=reference_key).first()
        if existing_tx:
            return True, {
                "awarded": False,
                "already_awarded": True,
                "transaction": existing_tx.to_dict(),
                "message": "Reward points have already been granted for this completed report.",
            }, 200

        # Calculate rule-based points
        points, base, bonus = cls.calculate_points_for_report(report)

        try:
            # Lock the reward account for atomic update
            account = (
                RewardAccount.query.filter_by(user_id=resident.id)
                .with_for_update()
                .first()
            )
            if not account:
                account = RewardAccount(
                    user_id=resident.id,
                    points_balance=0,
                    total_points_earned=0,
                    total_points_redeemed=0,
                    tier="Bronze",
                )
                db.session.add(account)
                db.session.flush()

            description = (
                f"Earned {points} pts for verified cleanup of {report.waste_category} waste "
                f"({report.report_code}) [Base: {base} pts"
                + (f", Priority Bonus: +{bonus} pts]" if bonus > 0 else "]")
            )

            tx = RewardTransaction(
                account_id=account.id,
                user_id=resident.id,
                report_id=report.id,
                points=points,
                transaction_type="Earned",
                reference_key=reference_key,
                description=description,
                created_at=datetime.now(timezone.utc),
            )
            db.session.add(tx)

            # Update account ledger
            account.points_balance += points
            account.total_points_earned += points
            account.recalculate_tier()
            account.updated_at = datetime.now(timezone.utc)

            db.session.commit()

            try:
                from app.services.notification_service import NotificationService
                NotificationService.create_notification(
                    recipient_user_id=resident.id,
                    role="resident",
                    notification_type="reward_credited",
                    title="EcoPoints Credited!",
                    message=f"Cleanup verified for report #{report.report_code}! You earned {points} EcoPoints. New Balance: {account.points_balance} pts ({account.tier} Tier).",
                    related_entity_type="reward_transaction",
                    related_entity_id=tx.id,
                    event_key=f"reward_earned_{report.id}",
                )
            except Exception:
                pass

            return True, {
                "awarded": True,
                "already_awarded": False,
                "points": points,
                "new_balance": account.points_balance,
                "tier": account.tier,
                "transaction": tx.to_dict(),
                "message": f"Successfully credited {points} EcoTrace reward points to {resident.full_name}.",
            }, 201

        except Exception as e:
            db.session.rollback()
            current_app.logger.exception("Failed to award points for report %s: %s", report_id, e)
            return False, "Failed to credit reward points due to a database conflict.", 500

    @classmethod
    def get_resident_summary(cls, user_id):
        """
        Returns the resident's points balance, lifetime earnings, current tier,
        and transaction history.
        """
        account = cls.get_or_create_account(user_id)
        transactions = (
            RewardTransaction.query.filter_by(user_id=user_id)
            .order_by(RewardTransaction.created_at.desc())
            .limit(50)
            .all()
        )

        return {
            "account": account.to_dict(),
            "transactions": [tx.to_dict() for tx in transactions],
            "tier_progress": {
                "current_tier": account.tier,
                "points_to_next_tier": cls._points_to_next_tier(account.total_points_earned),
            },
        }

    @classmethod
    def _points_to_next_tier(cls, total_earned):
        if total_earned < 200:
            return 200 - total_earned
        if total_earned < 500:
            return 500 - total_earned
        if total_earned < 1000:
            return 1000 - total_earned
        return 0  # Highest tier achieved

