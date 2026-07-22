if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        elif self.last_name:
            return self.last_name
        return self.email

    @property
    def is_locked(self):
        if self.account_locked_until is None:
            return False
        from datetime import datetime
        return datetime.utcnow() < self.account_locked_until

    def can_reset_password(self):
        if not self.password_reset_token or not self.password_reset_expires:
            return False
        from datetime import datetime
        return datetime.utcnow() < self.password_reset_expires

    def can_verify_email(self):
        if not self.email_verification_token or not self.email_verification_expires:
            return False
        from datetime import datetime
        return datetime.utcnow() < self.email_verification_expires


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    token = Column(String(255), unique=True, index=True, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_revoked = Column(Boolean, default=False, nullable=False)
    device_info = Column(Text, nullable=True)  # JSON with device/browser info
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="refresh_tokens")

    def __repr__(self):
        return f"<RefreshToken(id={self.id}, user_id={self.user_id}, expires_at={self.expires_at})>"

    @property
    def is_expired(self):
        from datetime import datetime
        return datetime.utcnow() > self.expires_at

    @property
    def is_valid(self):
        return not self.is_revoked and not self.is_expired