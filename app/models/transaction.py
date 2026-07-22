if TYPE_CHECKING:
    from app.models.account import Account
    from app.models.beneficiary import Beneficiary


class TransactionType(PyEnum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"
    PAYMENT = "payment"
    FEE = "fee"
    INTEREST = "interest"
    REVERSAL = "reversal"
    LOAN_DISBURSEMENT = "loan_disbursement"
    LOAN_REPAYMENT = "loan_repayment"
    CARD_PURCHASE = "card_purchase"
    CARD_ATM = "card_atm"
    BILL_PAYMENT = "bill_payment"


class TransactionStatus(PyEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REVERSED = "reversed"


class TransferType(PyEnum):
    INTERNAL = "internal"
    EXTERNAL = "external"
    INTERBANK = "interbank"
    INTERNATIONAL = "international"


class TransferStatus(PyEnum):
    INITIATED = "initiated"
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REQUIRES_OTP = "requires_otp"
    REQUIRES_APPROVAL = "requires_approval"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    reference = Column(String(50), unique=True, nullable=False, index=True)
    account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False, index=True)
    transaction_type = Column(Enum(TransactionType), nullable=False, index=True)
    status = Column(Enum(TransactionStatus), nullable=False, default=TransactionStatus.PENDING, index=True)
    
    # Amount and currency
    amount = Column(SQLDecimal(15, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    
    # Balance tracking
    balance_before = Column(SQLDecimal(15, 2), nullable=True)
    balance_after = Column(SQLDecimal(15, 2), nullable=True)
    
    # Transaction details
    description = Column(Text)
    narration = Column(String(500))
    
    # Related entities
    beneficiary_id = Column(UUID(as_uuid=True), ForeignKey("beneficiaries.id"), nullable=True)
    related_transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=True)
    
    # External references
    external_reference = Column(String(100), nullable=True, index=True)
    bank_reference = Column(String(100), nullable=True)
    gateway_reference = Column(String(100), nullable=True)
    
    # Fee information
    fee_amount = Column(SQLDecimal(10, 2), default=Decimal('0.00'))
    fee_description = Column(String(200))
    
    # Processing information
    processed_at = Column(DateTime, nullable=True)
    processed_by = Column(UUID(as_uuid=True), nullable=True)
    
    # Metadata
    metadata = Column(Text, nullable=True)
    tags = Column(String(500), nullable=True)
    
    # Audit fields
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    account = relationship("Account", back_populates="transactions")
    beneficiary = relationship("Beneficiary", back_populates="transactions")
    related_transaction = relationship("Transaction", remote_side=[id])
    transfers_as_source = relationship("Transfer", foreign_keys="Transfer.source_transaction_id", back_populates="source_transaction")
    transfers_as_destination = relationship("Transfer", foreign_keys="Transfer.destination_transaction_id", back_populates="destination_transaction")

    # Indexes for better query performance
    __table_args__ = (
        Index('ix_transactions_account_date', 'account_id', 'created_at'),
        Index('ix_transactions_status_type', 'status', 'transaction_type'),
        Index('ix_transactions_amount_date', 'amount', 'created_at'),
        Index('ix_transactions_external_ref', 'external_reference'),
    )

    def __repr__(self):
        return f"<Transaction(id={self.id}, reference='{self.reference}', type='{self.transaction_type}', amount={self.amount})>"

    @property
    def is_debit(self) -> bool:
        """Check if transaction is a debit (reduces account balance)"""
        debit_types = {
            TransactionType.WITHDRAWAL,
            TransactionType.TRANSFER,
            TransactionType.PAYMENT,
            TransactionType.FEE,
            TransactionType.CARD_PURCHASE,
            TransactionType.CARD_ATM,
            TransactionType.BILL_PAYMENT,
            TransactionType.LOAN_REPAYMENT
        }
        return self.transaction_type in debit_types

    @property
    def is_credit(self) -> bool:
        """Check if transaction is a credit (increases account balance)"""
        return not self.is_debit

    @property
    def is_pending(self) -> bool:
        """Check if transaction is in pending state"""
        return self.status in {TransactionStatus.PENDING, TransactionStatus.PROCESSING}

    @property
    def is_completed(self) -> bool:
        """Check if transaction is completed"""
        return self.status == TransactionStatus.COMPLETED

    @property
    def is_failed(self) -> bool:
        """Check if transaction failed or was cancelled"""
        return self.status in {TransactionStatus.FAILED, TransactionStatus.CANCELLED}

    def can_be_reversed(self) -> bool:
        """Check if transaction can be reversed"""
        reversible_types = {
            TransactionType.TRANSFER,
            TransactionType.PAYMENT,
            TransactionType.BILL_PAYMENT,
            TransactionType.CARD_PURCHASE
        }
        return (
            self.status == TransactionStatus.COMPLETED and
            self.transaction_type in reversible_types and
            not self.related_transaction_id  # Not already reversed
        )


class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    reference = Column(String(50), unique=True, nullable=False, index=True)
    
    # Source and destination
    source_account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False, index=True)
    destination_account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=True, index=True)
    beneficiary_id = Column(UUID(as_uuid=True), ForeignKey("beneficiaries.id"), nullable=True)
    
    # Transfer details
    transfer_type = Column(Enum(TransferType), nullable=False, index=True)
    status = Column(Enum(TransferStatus), nullable=False, default=TransferStatus.INITIATED, index=True)
    
    # Amount and currency
    amount = Column(SQLDecimal(15, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    
    # Exchange rate for international transfers
    exchange_rate = Column(SQLDecimal(10, 6), nullable=True)
    destination_amount = Column(SQLDecimal(15, 2), nullable=True)
    destination_currency = Column(String(3), nullable=True)
    
    # Transfer details
    purpose = Column(String(200), nullable=True)
    description = Column(Text)
    narration = Column(String(500))
    
    # Fee information
    fee_amount = Column(SQLDecimal(10, 2), default=Decimal('0.00'))
    fee_description = Column(String(200))
    
    # External bank details for external transfers
    destination_bank_code = Column(String(20), nullable=True)
    destination_bank_name = Column(String(100), nullable=True)
    destination_account_number = Column(String(50), nullable=True)
    destination_account_name = Column(String(100), nullable=True)
    
    # Routing information
    routing_number = Column(String(20), nullable=True)
    swift_code = Column(String(11), nullable=True)
    iban = Column(String(34), nullable=True)
    
    # Processing information
    scheduled_at = Column(DateTime, nullable=True)
    processed_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # OTP and approval
    requires_otp = Column(Boolean, default=False)
    otp_verified_at = Column(DateTime, nullable=True)
    requires_approval = Column(Boolean, default=False)
    approved_at = Column(DateTime, nullable=True)
    approved_by = Column(UUID(as_uuid=True), nullable=True)
    
    # Transaction references
    source_transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=True)
    destination_transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=True)
    
    # External references
    external_reference = Column(String(100), nullable=True, index=True)
    bank_reference = Column(String(100), nullable=True)
    gateway_reference = Column(String(100), nullable=True)
    
    # Error handling
    failure_reason = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    # Metadata
    metadata = Column(Text, nullable=True)
    
    # Audit fields
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    source_account = relationship("Account", foreign_keys=[source_account_id], back_populates="outgoing_transfers")
    destination_account = relationship("Account", foreign_keys=[destination_account_id], back_populates="incoming_transfers")
    beneficiary = relationship("Beneficiary", back_populates="transfers")
    source_transaction = relationship("Transaction", foreign_keys=[source_transaction_id], back_populates="transfers_as_source")
    destination_transaction = relationship("Transaction", foreign_keys=[destination_transaction_id], back_populates="transfers_as_destination")

    # Indexes for better query performance
    __table_args__ = (
        Index('ix_transfers_source_account_date', 'source_account_id', 'created_at'),
        Index('ix_transfers_dest_account_date', 'destination_account_id', 'created_at'),
        Index('ix_transfers_status_type', 'status', 'transfer_type'),
        Index('ix_transfers_scheduled', 'scheduled_at'),
        Index('ix_transfers_external_ref', 'external_reference'),
    )

    def __repr__(self):
        return f"<Transfer(id={self.id}, reference='{self.reference}', type='{self.transfer_type}', amount={self.amount})>"

    @property
    def is_internal(self) -> bool:
        """Check if transfer is internal (within same bank)"""
        return self.transfer_type == TransferType.INTERNAL

    @property
    def is_external(self) -> bool:
        """Check if transfer is external"""
        return self.transfer_type in {TransferType.EXTERNAL, TransferType.INTERBANK, TransferType.INTERNATIONAL}

    @property
    def is_international(self) -> bool:
        """Check if transfer is international"""
        return self.transfer_type == TransferType.INTERNATIONAL

    @property
    def is_pending(self) -> bool:
        """Check if transfer is in pending state"""
        return self.status in {
            TransferStatus.INITIATED,
            TransferStatus.PENDING,
            TransferStatus.IN_PROGRESS,
            TransferStatus.REQUIRES_OTP,
            TransferStatus.REQUIRES_APPROVAL
        }

    @property
    def is_completed(self) -> bool:
        """Check if transfer is completed"""
        return self.status == TransferStatus.COMPLETED

    @property
    def is_failed(self) -> bool:
        """Check if transfer failed or was cancelled"""
        return self.status in {TransferStatus.FAILED, TransferStatus.CANCELLED}

    @property
    def can_retry(self) -> bool:
        """Check if transfer can be retried"""
        return (
            self.status == TransferStatus.FAILED and
            self.retry_count < self.max_retries
        )

    @property
    def is_scheduled(self) -> bool:
        """Check if transfer is scheduled for future"""
        return (
            self.scheduled_at is not None and
            self.scheduled_at > datetime.utcnow()
        )

    def needs_otp_verification(self) -> bool:
        """Check if transfer needs OTP verification"""
        return (
            self.requires_otp and
            self.otp_verified_at is None and
            self.status == TransferStatus.REQUIRES_OTP
        )

    def needs_approval(self) -> bool:
        """Check if transfer needs approval"""
        return (
            self.requires_approval and
            self.approved_at is None and
            self.status == TransferStatus.REQUIRES_APPROVAL
        )