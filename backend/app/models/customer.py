"""Customer models for banking profiles and KYC."""
from datetime import datetime, date
from typing import List, Optional
from sqlalchemy import Date, DateTime, Enum, String, Text, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import uuid
import enum

from app.core.database import Base


class KYCStatus(enum.Enum):
    """KYC verification status."""
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    VERIFIED = "verified"
    REJECTED = "rejected"


class DocumentType(enum.Enum):
    """KYC document types."""
    NATIONAL_ID = "national_id"
    PASSPORT = "passport"
    DRIVERS_LICENSE = "drivers_license"
    UTILITY_BILL = "utility_bill"
    BANK_STATEMENT = "bank_statement"


class Customer(Base):
    """Customer profile model."""
    __tablename__ = "customers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )

    # Personal Information
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    phone_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    address: Mapped[str] = mapped_column(Text, nullable=False)

    # KYC Information
    kyc_status: Mapped[KYCStatus] = mapped_column(
        Enum(KYCStatus),
        default=KYCStatus.PENDING,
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
    user: Mapped[""User""] = relationship(""User"", back_populates="customer",),
    kyc_documents: Mapped[List["KYCDocument"]] = relationship(
        "KYCDocument",
        back_populates="customer",,
        cascade="all, delete-orphan"
    )
    accounts: Mapped[List[""Account""]] = relationship(
        ""Account"",
        back_populates="customer",,
        cascade="all, delete-orphan"
    )
    loans: Mapped[List[""Loan""]] = relationship(
        ""Loan"",
        back_populates="customer",,
        cascade="all, delete-orphan"
    )
    beneficiaries: Mapped[List[""Beneficiary""]] = relationship(
        ""Beneficiary"",
        back_populates="customer",,
        cascade="all, delete-orphan"
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self) -> str:

        return f"<Customer(id={self.id}, name={self.full_name}, kyc_status={self.kyc_status})>"


class KYCDocument(Base):
    """KYC document model."""
    __tablename__ = "kyc_documents"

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

    document_type: Mapped[DocumentType] = mapped_column(
        Enum(DocumentType),
        nullable=False
    )
    document_number: Mapped[str] = mapped_column(String(100), nullable=False)
    document_url: Mapped[str] = mapped_column(Text, nullable=False)

    verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    customer: Mapped["Customer"] = relationship("Customer", back_populates="kyc_documents")

    def __repr__(self) -> str:
        return f"<KYCDocument(id={self.id}, type={self.document_type}, customer_id={self.customer_id})>"
