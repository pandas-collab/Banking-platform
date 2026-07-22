"""Card models for debit and credit cards."""
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import Date, DateTime, Enum, String, Numeric, ForeignKey, func, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import uuid
import enum

from app.core.database import Base


class CardType(enum.Enum):
    """Card types."""
    DEBIT = "debit"
    CREDIT = "credit"
    PREPAID = "prepaid"


class CardStatus(enum.Enum):
    """Card status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class Card(Base):
    """Banking card model."""
    __tablename__ = "cards"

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

    card_number: Mapped[str] = mapped_column(
        String(19),  # Masked format: ****-****-****-1234
        unique=True,
        nullable=False,
        index=True
    )
    card_type: Mapped[CardType] = mapped_column(
        Enum(CardType),
        nullable=False,
        index=True
    )
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    cvv: Mapped[str] = mapped_column(String(4), nullable=False)  # Encrypted

    status: Mapped[CardStatus] = mapped_column(
        Enum(CardStatus),
        default=CardStatus.ACTIVE,
        nullable=False,
        index=True
    )

    # Limits and controls
    daily_limit: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal('1000.00'),
        nullable=False
    )
    monthly_limit: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        default=Decimal('10000.00'),
        nullable=False
    )

    # Card details
    cardholder_name: Mapped[str] = mapped_column(String(100), nullable=False)
    pin_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    # Activation and blocking
    activated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    blocked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    block_reason: Mapped[str] = mapped_column(String(500), nullable=True)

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
    account: Mapped[""Account""] = relationship(""Account"", back_populates="cards",),

    # Database indexes
    __table_args__ = (
        Index('idx_card_account_status', 'account_id', 'status'),
        Index('idx_card_type_status', 'card_type', 'status'),
        Index('idx_card_expiry', 'expiry_date'),
    )

    @property
    def is_expired(self) -> bool:
        """Check if card is expired."""
        return self.expiry_date < date.today()

    @property
    def masked_number(self) -> str:
        """Return masked card number."""
        if len(self.card_number) >= 4:
            return f"****-****-****-{self.card_number[-4:]}"
        return "****-****-****-****"

    def __repr__(self) -> str:
        return f"<Card(id={self.id}, number={self.masked_number}, type={self.card_type})>"
