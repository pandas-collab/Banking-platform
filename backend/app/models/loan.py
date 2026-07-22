from sqlalchemy import Column, Integer, String, Decimal, DateTime, ForeignKey, Enum, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base
import enum

class LoanType(enum.Enum):
    PERSONAL = "personal"
    HOME = "home"
    AUTO = "auto"
    EDUCATION = "education"
    BUSINESS = "business"

class LoanStatus(enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ACTIVE = "active"
    CLOSED = "closed"
    DEFAULTED = "defaulted"

class Loan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    loan_type = Column(Enum(LoanType), nullable=False)
    principal_amount = Column(Decimal(15, 2), nullable=False)
    interest_rate = Column(Decimal(5, 2), nullable=False)
    tenure_months = Column(Integer, nullable=False)
    monthly_emi = Column(Decimal(10, 2), nullable=False)
    outstanding_amount = Column(Decimal(15, 2), nullable=False)
    status = Column(Enum(LoanStatus), default=LoanStatus.PENDING, nullable=False)
    purpose = Column(Text, nullable=True)
    collateral_details = Column(Text, nullable=True)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    disbursed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    customer = relationship("Customer")
    approver = relationship("User")
    repayments = relationship("LoanRepayment", back_populates="loan")

class LoanRepayment(Base):
    __tablename__ = "loan_repayments"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)
    amount = Column(Decimal(10, 2), nullable=False)
    principal_amount = Column(Decimal(10, 2), nullable=False)
    interest_amount = Column(Decimal(10, 2), nullable=False)
    payment_date = Column(DateTime(timezone=True), server_default=func.now())
    due_date = Column(DateTime(timezone=True), nullable=False)
    is_overdue = Column(Boolean, default=False)

    # Relationships
    loan = relationship("Loan", back_populates="repayments")
