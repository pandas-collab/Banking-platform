"""Transaction models for banking operations."""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from sqlalchemy import DateTime, Enum, String, Numeric, Text, ForeignKey, func, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import uuid
import enum

from app.core.database import Base


class TransactionType(enum.Enum):
    """Transaction types."""
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    PAYMENT = "payment"
    FEE = "fee"
    INTEREST = "interest"
    LOAN_DISBURSEMENT = "loan_disbursement"
    LOAN_REPAYMENT = "loan_repayment"


class TransactionStatus(enum.Enum):
    """Transaction status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TransferStatus(enum.Enum):
    """Transfer status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

    CANCELLED = "cancelled"


class Transaction(Base):
    """Transaction model."""
    __tablename__ = "transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    transaction_type: Mapped[TransactionType] = mapped_column(
        Enum(TransactionType),
        nullable=False,
        index=True
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(3),
        default="USD",
        nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(
        Enum(TransactionStatus),
        default=TransactionStatus.PENDING,
        nullable=False,
        index=True
    )
    reference_number: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    # Balance tracking
    balance_before: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2))
    balance_after: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )

    # Relationships
    account: Mapped[""Account""] = relationship(""Account"", back_populates="transactions",),

    # Database indexes
    __table_args__ = (
        Index('idx_transaction_account_date', 'account_id', 'created_at'),
        Index('idx_transaction_type_status', 'transaction_type', 'status'),
        Index('idx_transaction_reference', 'reference_number'),
    )

    def __repr__(self) -> str:
        return f"<Transaction(id={self.id}, type={self.transaction_type}, amount={self.amount})>"


class Transfer(Base):
    """Transfer model for account-to-account transfers."""
    __tablename__ = "transfers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    from_account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    to_account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(3),
        default="USD",
        nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[TransferStatus] = mapped_column(
        Enum(TransferStatus),
        default=TransferStatus.PENDING,
        nullable=False,
        index=True
    )
    reference_number: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )

    # Relationships
    from_account: Mapped[""Account""] = relationship(
        ""Account"",
        foreign_keys=[from_account_id],
        back_populates="outgoing_transfers"
    )
    to_account: Mapped[""Account""] = relationship(
        ""Account"",
        foreign_keys=[to_account_id],
        back_populates="incoming_transfers"
    )

    # Database indexes
    __table_args__ = (
        Index('idx_transfer_from_account_date', 'from_account_id', 'created_at'),
        Index('idx_transfer_to_account_date', 'to_account_id', 'created_at'),
        Index('idx_transfer_status', 'status'),
    )

    def __repr__(self) -> str:
        return f"<Transfer(id={self.id}, amount={self.amount}, from={self.from_account_id})>"
