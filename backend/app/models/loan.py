"""Loan models for banking loans and repayments."""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import DateTime, Enum, String, Numeric, Integer, ForeignKey, func, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import uuid
import enum

from app.core.database import Base


class LoanType(enum.Enum):
    """Loan types."""
    PERSONAL = "personal"
    HOME = "home"
    AUTO = "auto"
    BUSINESS = "business"
    EDUCATION = "education"


class LoanStatus(enum.Enum):
    """Loan status."""
    PENDING = "pending"
    APPROVED = "approved"
    ACTIVE = "active"
    COMPLETED = "completed"
    DEFAULTED = "defaulted"
    CANCELLED = "cancelled"


class RepaymentStatus(enum.Enum):
    """Repayment status."""
    PENDING = "pending"
    PAID = "paid"
    OVERDUE = "overdue"

    PARTIAL = "partial"


class Loan(Base):
    """Loan model."""
    __tablename__ = "loans"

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

    loan_type: Mapped[LoanType] = mapped_column(
        Enum(LoanType),
        nullable=False,
        index=True
    )
    principal_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    interest_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        nullable=False
    )
    term_months: Mapped[int] = mapped_column(Integer, nullable=False)
    monthly_payment: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    outstanding_balance: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    status: Mapped[LoanStatus] = mapped_column(
        Enum(LoanStatus),
        default=LoanStatus.PENDING,
        nullable=False,
        index=True
    )

    # Loan details
    loan_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )
    purpose: Mapped[Optional[str]] = mapped_column(String(500))
    collateral_description: Mapped[Optional[str]] = mapped_column(String(1000))

    # Important dates
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    disbursed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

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
    customer: Mapped[""Customer""] = relationship(""Customer"", back_populates="loans",),
    repayments: Mapped[List["LoanRepayment"]] = relationship(
        "LoanRepayment",
        back_populates="loan",,
        cascade="all, delete-orphan",
        order_by="LoanRepayment.payment_date"
    )

    # Database indexes
    __table_args__ = (
        Index('idx_loan_customer_status', 'customer_id', 'status'),
        Index('idx_loan_type_status', 'loan_type', 'status'),
        Index('idx_loan_due_date', 'due_date'),
    )

    def __repr__(self) -> str:
        return f"<Loan(id={self.id}, number={self.loan_number}, amount={self.principal_amount})>"


class LoanRepayment(Base):
    """Loan repayment model."""
    __tablename__ = "loan_repayments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    loan_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("loans.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    principal_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    interest_amount: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False
    )
    payment_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )
    due_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    status: Mapped[RepaymentStatus] = mapped_column(
        Enum(RepaymentStatus),
        default=RepaymentStatus.PENDING,
        nullable=False,
        index=True
    )

    # Payment tracking
    transaction_reference: Mapped[Optional[str]] = mapped_column(String(100))
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    loan: Mapped["Loan"] = relationship("Loan", back_populates="repayments",)

    # Database indexes
    __table_args__ = (
        Index('idx_repayment_loan_date', 'loan_id', 'payment_date'),
        Index('idx_repayment_status', 'status'),
        Index('idx_repayment_due_date', 'due_date'),
    )

    def __repr__(self) -> str:
        return f"<LoanRepayment(id={self.id}, loan_id={self.loan_id}, amount={self.amount})>"
