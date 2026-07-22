"""Account models for banking accounts."""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import DateTime, Enum, String, Numeric, ForeignKey, func, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import uuid
import enum

from app.core.database import Base


class AccountType(enum.Enum):
    """Account types."""
    SAVINGS = "savings"
    CHECKING = "checking"
    BUSINESS = "business"
    FIXED_DEPOSIT = "fixed_deposit"


class AccountStatus(enum.Enum):
    """Account status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    CLOSED = "closed"


class Account(Base):
    """Banking account model."""
    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    account_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )
    account_type: Mapped[AccountType] = mapped_column(
        Enum(AccountType),
        nullable=False,
        index=True
    )
    balance: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal('0.00'),
        nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(3),
        default="USD",
        nullable=False
    )
    status: Mapped[AccountStatus] = mapped_column(
        Enum(AccountStatus),
        default=AccountStatus.ACTIVE,
        nullable=False,
        index=True
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationships
    customer: Mapped[""Customer""] = relationship(""Customer"", back_populates="accounts",),
    transactions: Mapped[List[""Transaction""]] = relationship(
        ""Transaction"",
        back_populates="account",,
        cascade="all, delete-orphan"
    )
    cards: Mapped[List[""Card""]] = relationship(
        ""Card"",
        back_populates="account",,
        cascade="all, delete-orphan"
    )
    outgoing_transfers: Mapped[List[""Transfer""]] = relationship(
        ""Transfer"",
        foreign_keys=""Transfer".from_account_id",
        back_populates="from_account",
        cascade="all, delete-orphan"
    )
    incoming_transfers: Mapped[List[""Transfer""]] = relationship(
        ""Transfer"",
        foreign_keys=""Transfer".to_account_id",
        back_populates="to_account"
    )

    # Database indexes
    __table_args__ = (
        Index('idx_account_customer_type', 'customer_id', 'account_type'),
        Index('idx_account_status_type', 'status', 'account_type'),
    )

    def __repr__(self) -> str:
        return f"<Account(id={self.id}, number={self.account_number}, balance={self.balance})>"
