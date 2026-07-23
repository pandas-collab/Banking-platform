"""
Customer CRUD operations
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


def create(db: Session, obj_in: CustomerCreate, user_id: int) -> Customer:
    """Create a new customer"""
    db_obj = Customer(
        user_id=user_id,
        first_name=obj_in.first_name,
        last_name=obj_in.last_name,
        email=obj_in.email,
        phone=obj_in.phone,
        address=obj_in.address,
        city=obj_in.city,
        state=obj_in.state,
        postal_code=obj_in.postal_code,
        country=obj_in.country,
        date_of_birth=obj_in.date_of_birth,
        kyc_status="pending"
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def get_customer_by_user_id(db: Session, user_id: int) -> Optional[Customer]:
    """Get customer by user ID"""
    return db.query(Customer).filter(Customer.user_id == user_id).first()


def get_customer_by_id(db: Session, customer_id: int) -> Optional[Customer]:
    """Get customer by customer ID"""
    return db.query(Customer).filter(Customer.id == customer_id).first()


def get_customers(db: Session, skip: int = 0, limit: int = 100) -> List[Customer]:
    """Get all customers"""
    return db.query(Customer).offset(skip).limit(limit).all()


def update_customer_profile(
    db: Session, customer_id: int, profile_update: CustomerUpdate
) -> Customer:
    """Update customer profile"""
    customer = get_customer_by_id(db, customer_id)
    if not customer:
        raise ValueError("Customer not found")

    update_data = profile_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer_id: int) -> bool:
    """Delete customer"""
    customer = get_customer_by_id(db, customer_id)
    if not customer:
        return False

    db.delete(customer)
    db.commit()
    return True


def update_kyc_status(db: Session, customer_id: int, status: str) -> Customer:
    """Update customer KYC status"""
    customer = get_customer_by_id(db, customer_id)
    if not customer:
        raise ValueError("Customer not found")

    customer.kyc_status = status
    db.commit()
    db.refresh(customer)
    return customer
