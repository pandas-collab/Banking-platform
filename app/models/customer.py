if self.middle_name:
            parts.append(self.middle_name)
        parts.append(self.last_name)
        return " ".join(parts)

    @property
    def full_address(self):
        """Get the customer's full address."""
        parts = []
        if self.address_line_1:
            parts.append(self.address_line_1)
        if self.address_line_2:
            parts.append(self.address_line_2)
        if self.city:
            parts.append(self.city)
        if self.state:
            parts.append(self.state)
        if self.country:
            parts.append(self.country)
        if self.postal_code:
            parts.append(self.postal_code)
        return ", ".join(parts)

    @property
    def is_kyc_verified(self):
        """Check if customer has completed KYC verification."""
        return self.kyc_status == KYCStatus.APPROVED

    @property
    def is_active(self):
        """Check if customer is active."""
        return self.status == CustomerStatus.ACTIVE

    @property
    def can_transact(self):
        """Check if customer can perform transactions."""
        return self.is_active and self.is_kyc_verified


class KYCDocument(Base):
    __tablename__ = "kyc_documents"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    
    # Document Information
    document_type = Column(Enum(DocumentType), nullable=False)
    document_number = Column(String(100))
    document_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    
    # Verification Information
    status = Column(Enum(DocumentStatus), default=DocumentStatus.UPLOADED, nullable=False)
    verified_at = Column(DateTime(timezone=True))
    verified_by = Column(Integer, ForeignKey("users.id"))
    rejection_reason = Column(Text)
    
    # Document Metadata
    issue_date = Column(DateTime(timezone=True))
    expiry_date = Column(DateTime(timezone=True))
    issuing_authority = Column(String(200))
    
    # AI/ML Verification Results
    ocr_data = Column(Text)  # JSON string of extracted text
    confidence_score = Column(DECIMAL(3, 2))  # 0.00 to 1.00
    face_match_score = Column(DECIMAL(3, 2))  # For selfie verification
    
    # Security
    hash_value = Column(String(64))  # SHA-256 hash of the file
    encrypted = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    customer = relationship("Customer", back_populates="kyc_documents")
    verified_by_user = relationship("User", foreign_keys=[verified_by])

    def __repr__(self):
        return f"<KYCDocument(id={self.id}, customer_id={self.customer_id}, type='{self.document_type}', status='{self.status}')>"

    @property
    def is_approved(self):
        """Check if document is approved."""
        return self.status == DocumentStatus.APPROVED

    @property
    def is_expired(self):
        """Check if document is expired."""
        if not self.expiry_date:
            return False
        from datetime import datetime, timezone
        return datetime.now(timezone.utc) > self.expiry_date

    @property
    def needs_renewal(self):
        """Check if document needs renewal (expires within 30 days)."""
        if not self.expiry_date:
            return False
        from datetime import datetime, timezone, timedelta
        thirty_days_from_now = datetime.now(timezone.utc) + timedelta(days=30)
        return self.expiry_date <= thirty_days_from_now