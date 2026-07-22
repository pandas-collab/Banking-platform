"""Beneficiary models for transfer recipients."""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, String, Text, ForeignKey, func, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import uuid

from app.core.database import Base


class Beneficiary(Base):
    """Beneficiary model for transfer recipients."""
    __tablename__ = "beneficiaries"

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

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    account_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    bank_name: Mapped[str] = mapped_column(String(100), nullable=False)
    bank_code: Mapped[str] = mapped_column(String(20), nullable=True)
    branch_name: Mapped[str] = mapped_column(String(100), nullable=True)

    # Additional details
    nickname: Mapped[str] = mapped_column(String(100), nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Contact information
    email: Mapped[str] = mapped_column(String(255), nullable=True)
    phone_number: Mapped[str] = mapped_column(String(20), nullable=True)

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
    last_used_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationships
    customer: Mapped[""Customer""] = relationship(""Customer"", back_populates="beneficiaries",),

    # Database indexes
    __table_args__ = (
        Index('idx_beneficiary_customer_favorite', 'customer_id', 'is_favorite'),
        Index('idx_beneficiary_account_bank', 'account_number', 'bank_code'),
        Index('idx_beneficiary_name', 'name'),
    )

    def __repr__(self) -> str:
        return f"<Beneficiary(id={self.id}, name={self.name}, account={self.account_number})>"
