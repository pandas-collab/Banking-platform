foreign_keys="Transfer.from_account_id",
        back_populates="from_account"
    )
    
    # Incoming transfers (to this account)
    incoming_transfers = relationship(
        "Transfer",
        foreign_keys="Transfer.to_account_id", 
        back_populates="to_account"
    )

    # Indexes for performance
    __table_args__ = (
        Index('ix_accounts_customer_status', 'customer_id', 'status'),
        Index('ix_accounts_type_status', 'account_type', 'status'),
        Index('ix_accounts_created_at', 'created_at'),
        Index('ix_accounts_balance', 'balance'),
    )

    def __repr__(self):
        return f"<Account(id={self.id}, account_number='{self.account_number}', type='{self.account_type}', balance={self.balance})>"

    def calculate_available_balance(self) -> PyDecimal:
        """Calculate available balance considering pending transactions and overdraft"""
        available = self.balance - self.pending_balance
        
        if self.overdraft_protection and self.overdraft_limit:
            available += self.overdraft_limit
            
        return max(available, PyDecimal('0.00'))

    def can_withdraw(self, amount: PyDecimal) -> bool:
        """Check if withdrawal amount is allowed"""
        if amount <= 0:
            return False
            
        available = self.calculate_available_balance()
        
        # Check available balance
        if amount > available:
            return False
            
        # Check daily withdrawal limit
        if self.daily_withdrawal_limit and amount > self.daily_withdrawal_limit:
            return False
            
        return True

    def can_transfer(self, amount: PyDecimal) -> bool:
        """Check if transfer amount is allowed"""
        if amount <= 0:
            return False
            
        available = self.calculate_available_balance()
        
        # Check available balance
        if amount > available:
            return False
            
        # Check daily transfer limit
        if self.daily_transfer_limit and amount > self.daily_transfer_limit:
            return False
            
        return True

    def is_active(self) -> bool:
        """Check if account is active and can be used"""
        return self.status == AccountStatus.ACTIVE

    def is_below_minimum_balance(self) -> bool:
        """Check if account balance is below minimum required"""
        if not self.minimum_balance:
            return False
        return self.balance < self.minimum_balance

    def get_account_summary(self) -> dict:
        """Get account summary information"""
        return {
            "account_number": self.account_number,
            "account_type": self.account_type,
            "status": self.status,
            "balance": float(self.balance),
            "available_balance": float(self.calculate_available_balance()),
            "currency": self.currency,
            "is_primary": self.is_primary,
            "last_transaction_date": self.last_transaction_date,
            "created_at": self.created_at
        }