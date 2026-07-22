from sqlalchemy import Column, Integer, String, Decimal, DateTime, ForeignKey, Enum, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class TransactionType(str, enum.Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_DEBIT = "transfer_debit"
    TRANSFER_CREDIT = "transfer_credit"
    PAYMENT = "payment"
    FEE = "fee"
    INTEREST = "interest"
    LOAN_DISBURSEMENT = "loan_disbursement"
    LOAN_REPAYMENT = "loan_repayment"
    CARD_PURCHASE = "card_purchase"
    CARD_REFUND = "card_refund"
    ATM_WITHDRAWAL = "atm_withdrawal"


class TransactionStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REVERSED = "reversed"


class TransferStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TransferType(str, enum.Enum):
    INTERNAL = "internal"
    EXTERNAL = "external"
    INTERBANK = "interbank"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(50), unique=True, index=True, nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Decimal(15, 2), nullable=False)
    balance_before = Column(Decimal(15, 2), nullable=False)
    balance_after = Column(Decimal(15, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    description = Column(Text, nullable=True)
    reference_number = Column(String(100), nullable=True, index=True)
    external_reference = Column(String(100), nullable=True)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    fee_amount = Column(Decimal(10, 2), default=0, nullable=False)
    metadata = Column(Text, nullable=True)
    
    # Related transaction (for reversals, corrections)
    related_transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    
    # Payment gateway or processor info
    processor_reference = Column(String(100), nullable=True)
    processor_response = Column(Text, nullable=True)
    
    # Timestamps
    initiated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    processed_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    account = relationship("Account", back_populates="transactions")
    related_transaction = relationship("Transaction", remote_side=[id])
    transfers_as_source = relationship("Transfer", foreign_keys="Transfer.source_transaction_id", back_populates="source_transaction")
    transfers_as_destination = relationship("Transfer", foreign_keys="Transfer.destination_transaction_id", back_populates="destination_transaction")

    def __repr__(self):
        return f"<Transaction(id={self.id}, transaction_id='{self.transaction_id}', type='{self.type}', amount={self.amount})>"


class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True, index=True)
    transfer_id = Column(String(50), unique=True, index=True, nullable=False)
    
    # Source account info
    source_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    source_transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    
    # Destination account info
    destination_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    destination_transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    
    # External transfer details
    destination_bank_code = Column(String(20), nullable=True)
    destination_account_number = Column(String(50), nullable=True)
    destination_account_name = Column(String(200), nullable=True)
    destination_bank_name = Column(String(200), nullable=True)
    
    # Transfer details
    type = Column(Enum(TransferType), nullable=False)
    amount = Column(Decimal(15, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    exchange_rate = Column(Decimal(10, 6), nullable=True)
    converted_amount = Column(Decimal(15, 2), nullable=True)
    
    # Fees and charges
    transfer_fee = Column(Decimal(10, 2), default=0, nullable=False)
    exchange_fee = Column(Decimal(10, 2), default=0, nullable=False)
    total_charges = Column(Decimal(10, 2), default=0, nullable=False)
    
    # Transfer info
    description = Column(Text, nullable=True)
    reference_number = Column(String(100), nullable=True)
    beneficiary_reference = Column(String(100), nullable=True)
    purpose_code = Column(String(10), nullable=True)
    
    # Status and processing
    status = Column(Enum(TransferStatus), default=TransferStatus.PENDING, nullable=False)
    failure_reason = Column(Text, nullable=True)
    
    # External processing
    external_reference = Column(String(100), nullable=True)
    processor_reference = Column(String(100), nullable=True)
    processor_response = Column(Text, nullable=True)
    
    # Beneficiary info (if linked)
    beneficiary_id = Column(Integer, ForeignKey("beneficiaries.id"), nullable=True)
    
    # Risk and compliance
    risk_score = Column(Integer, nullable=True)
    compliance_status = Column(String(20), nullable=True)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    initiated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    processed_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    source_account = relationship("Account", foreign_keys=[source_account_id], back_populates="outgoing_transfers")
    destination_account = relationship("Account", foreign_keys=[destination_account_id], back_populates="incoming_transfers")
    source_transaction = relationship("Transaction", foreign_keys=[source_transaction_id], back_populates="transfers_as_source")
    destination_transaction = relationship("Transaction", foreign_keys=[destination_transaction_id], back_populates="transfers_as_destination")
    beneficiary = relationship("Beneficiary", back_populates="transfers")
    reviewer = relationship("User", foreign_keys=[reviewed_by])

    def __repr__(self):
        return f"<Transfer(id={self.id}, transfer_id='{self.transfer_id}', type='{self.type}', amount={self.amount})>"