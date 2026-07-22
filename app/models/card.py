if len(self.card_number) >= 4:
            return f"****-****-****-{self.card_number[-4:]}"
        return "****-****-****-****"

    def is_transaction_allowed(self, amount: Decimal, transaction_type: str = "purchase") -> tuple[bool, str]:
        """
        Check if a transaction is allowed based on card status and limits
        Returns (is_allowed, reason)
        """
        if not self.is_active:
            return False, f"Card is {self.status}"
        
        if self.is_expired:
            return False, "Card has expired"
        
        if self.failed_pin_attempts >= 3:
            return False, "Card is blocked due to multiple failed PIN attempts"
        
        # Check daily limit (this would require calculating today's transactions in actual implementation)
        if amount > self.daily_limit:
            return False, f"Transaction amount exceeds daily limit of {self.daily_limit}"
        
        # Check ATM limit for ATM transactions
        if transaction_type == "atm_withdrawal" and amount > self.atm_limit:
            return False, f"ATM withdrawal amount exceeds limit of {self.atm_limit}"
        
        return True, "Transaction allowed"

    def increment_failed_pin_attempts(self):
        """Increment failed PIN attempts and block card if limit reached"""
        self.failed_pin_attempts += 1
        if self.failed_pin_attempts >= 3:
            self.status = CardStatus.BLOCKED.value
            self.blocked_reason = "Multiple failed PIN attempts"
            self.blocked_at = func.now()

    def reset_failed_pin_attempts(self):
        """Reset failed PIN attempts counter"""
        self.failed_pin_attempts = 0

    def block_card(self, reason: str, blocked_by: str = None):
        """Block the card with specified reason"""
        self.status = CardStatus.BLOCKED.value
        self.blocked_reason = reason
        self.blocked_at = func.now()
        if blocked_by:
            self.updated_by = blocked_by

    def unblock_card(self, unblocked_by: str = None):
        """Unblock the card"""
        self.status = CardStatus.ACTIVE.value
        self.blocked_reason = None
        self.blocked_at = None
        self.failed_pin_attempts = 0
        if unblocked_by:
            self.updated_by = unblocked_by

    def update_last_used(self):
        """Update the last used timestamp"""
        self.last_used_at = func.now()