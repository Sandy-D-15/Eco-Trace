from datetime import datetime, timezone
from app.extensions import db


class RewardAccount(db.Model):
    """
    Maintains the persistent points ledger and tier status for an EcoTrace resident.
    """
    __tablename__ = "reward_accounts"

    TIERS = ["Bronze", "Silver", "Gold", "Green Champion"]

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    points_balance = db.Column(db.Integer, nullable=False, default=0, server_default="0")
    total_points_earned = db.Column(db.Integer, nullable=False, default=0, server_default="0")
    total_points_redeemed = db.Column(db.Integer, nullable=False, default=0, server_default="0")

    tier = db.Column(
        db.String(30),
        nullable=False,
        default="Bronze",
        server_default="Bronze",
    )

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
    )

    # Relationships
    user = db.relationship("User", backref=db.backref("reward_account", uselist=False))
    transactions = db.relationship(
        "RewardTransaction",
        backref="account",
        lazy="dynamic",
        order_by="desc(RewardTransaction.created_at)",
    )

    def recalculate_tier(self):
        """Tier thresholds based on total lifetime points earned."""
        pts = self.total_points_earned
        if pts >= 1000:
            self.tier = "Green Champion"
        elif pts >= 500:
            self.tier = "Gold"
        elif pts >= 200:
            self.tier = "Silver"
        else:
            self.tier = "Bronze"

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.full_name if self.user else None,
            "points_balance": self.points_balance,
            "total_points_earned": self.total_points_earned,
            "total_points_redeemed": self.total_points_redeemed,
            "tier": self.tier,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class RewardTransaction(db.Model):
    """
    Immutable ledger entry recording every points credit or debit.
    Enforces idempotency and eliminates duplicate awards via reference_key unique index.
    """
    __tablename__ = "reward_transactions"

    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(
        db.Integer,
        db.ForeignKey("reward_accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    report_id = db.Column(
        db.Integer,
        db.ForeignKey("waste_reports.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Positive for credit/earned, negative for debit/redeemed
    points = db.Column(db.Integer, nullable=False)

    transaction_type = db.Column(
        db.String(30),
        nullable=False,
        default="Earned",
    )  # "Earned", "Redeemed", "Bonus", "Adjustment"

    # Unique reference key preventing double-awarding (e.g. REPORT-RPT-20261109-001-EARN)
    reference_key = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
        index=True,
    )

    description = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.current_timestamp(),
        index=True,
    )

    # Relationships
    report = db.relationship("WasteReport", backref="reward_transactions")
    user = db.relationship("User", backref="reward_transactions")

    def to_dict(self):
        return {
            "id": self.id,
            "account_id": self.account_id,
            "user_id": self.user_id,
            "report_id": self.report_id,
            "report_code": self.report.report_code if self.report else None,
            "report_title": self.report.title if self.report else None,
            "points": self.points,
            "transaction_type": self.transaction_type,
            "reference_key": self.reference_key,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

