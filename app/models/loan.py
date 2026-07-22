if self.principal_amount:
            self.outstanding_balance = self.principal_amount
    
    @property
    def total_amount(self):
        """Calculate total amount to be repaid over loan term"""
        if self.monthly_payment and self.term_months:
            return self.monthly_payment * self.term_months
        return PyDecimal('0.00')
    
    @property
    def total_interest(self):
        """Calculate total interest over loan term"""
        return self.total_amount - self.principal_amount if self.principal_amount else PyDecimal('0.00')
    
    @property
    def payments_made(self):
        """Count of payments made"""
        return len([r for r in self.repayments if r.status == RepaymentStatus.PAID])
    
    @property
    def remaining_payments(self):
        """Number of payments remaining"""
        return max(0, self.term_months - self.payments_made)
    
    @property
    def is_overdue(self):
        """Check if loan has overdue payments"""
        return any(r.status == RepaymentStatus.OVERDUE for r in self.repayments)
    
    @property
    def days_overdue(self):
        """Calculate maximum days overdue across all payments"""
        if not self.is_overdue:
            return 0
        
        overdue_days = []
        current_date = datetime.utcnow().date()
        
        for repayment in self.repayments:
            if repayment.status == RepaymentStatus.OVERDUE and repayment.due_date:
                days = (current_date - repayment.due_date.date()).days
                overdue_days.append(max(0, days))
        
        return max(overdue_days) if overdue_days else 0
    
    def __repr__(self):
        return f"<Loan(id={self.id}, loan_number={self.loan_number}, customer_id={self.customer_id}, status={self.status})>"


class LoanRepayment(Base):
    __tablename__ = "loan_repayments"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)
    installment_number = Column(Integer, nullable=False)
    
    # Payment details
    due_date = Column(DateTime(timezone=True), nullable=False)
    amount_due = Column(Decimal(10, 2), nullable=False)
    principal_amount = Column(Decimal(10, 2), nullable=False)
    interest_amount = Column(Decimal(10, 2), nullable=False)
    
    # Payment status
    status = Column(SQLEnum(RepaymentStatus), default=RepaymentStatus.PENDING, nullable=False)
    amount_paid = Column(Decimal(10, 2), nullable=False, default=0)
    paid_date = Column(DateTime(timezone=True), nullable=True)
    
    # Late fees and penalties
    late_fee = Column(Decimal(8, 2), nullable=False, default=0)
    penalty_amount = Column(Decimal(8, 2), nullable=False, default=0)
    waived_amount = Column(Decimal(8, 2), nullable=False, default=0)
    
    # Payment method and reference
    payment_method = Column(String(50), nullable=True)  # auto_debit, manual_payment, etc.
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    payment_reference = Column(String(100), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    waiver_reason = Column(Text, nullable=True)
    processed_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    loan = relationship("Loan", back_populates="repayments")
    transaction = relationship("Transaction", back_populates="loan_repayment")
    processed_by = relationship("User", back_populates="processed_repayments")
    
    @property
    def total_amount_due(self):
        """Calculate total amount due including fees and penalties"""
        return self.amount_due + self.late_fee + self.penalty_amount - self.waived_amount
    
    @property
    def remaining_balance(self):
        """Calculate remaining balance for this installment"""
        return max(PyDecimal('0.00'), self.total_amount_due - self.amount_paid)
    
    @property
    def is_fully_paid(self):
        """Check if installment is fully paid"""
        return self.amount_paid >= self.total_amount_due
    
    @property
    def is_overdue(self):
        """Check if payment is overdue"""
        if self.status == RepaymentStatus.PAID:
            return False
        return datetime.utcnow() > self.due_date
    
    @property
    def days_overdue(self):
        """Calculate days overdue"""
        if not self.is_overdue:
            return 0
        return (datetime.utcnow().date() - self.due_date.date()).days
    
    def __repr__(self):
        return f"<LoanRepayment(id={self.id}, loan_id={self.loan_id}, installment={self.installment_number}, status={self.status})>"