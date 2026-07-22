"""
Background tasks for KYC processing
"""
from celery import Celery
from app.core.celery_app import celery_app
from app.services.kyc import kyc_service
from app.crud import customer as customer_crud
from app.core.database import SessionLocal


@celery_app.task
def process_kyc_document_task(customer_id: int, document_id: str):
    """Background task to process KYC document"""
    try:
        # Process the document
        result = kyc_service.process_document(customer_id, document_id)

        # Update database with results
        db = SessionLocal()
        try:
            if result['status'] == 'processed':
                # Update customer KYC status if needed
                customer_crud.update_kyc_status(db, customer_id, 'documents_processed')
        finally:
            db.close()

        return result
    except Exception as e:
        # Log error and update status
        print(f"Error processing KYC document: {str(e)}")
        return {'status': 'error', 'error': str(e)}


@celery_app.task
def verify_customer_identity_task(customer_id: int):
    """Background task to verify customer identity"""
    try:
        # Get customer documents and verify
        result = kyc_service.verify_identity(customer_id, [])

        # Update database with verification results
        db = SessionLocal()
        try:
            customer_crud.update_kyc_status(db, customer_id, result['status'])
        finally:
            db.close()

        return result
    except Exception as e:
        print(f"Error verifying customer identity: {str(e)}")
        return {'status': 'error', 'error': str(e)}


@celery_app.task
def periodic_kyc_review_task():
    """Periodic task to review pending KYC applications"""
    try:
        # Mock implementation for periodic review
        print("Running periodic KYC review...")
        return {'status': 'completed', 'reviewed_count': 0}
    except Exception as e:
        print(f"Error in periodic KYC review: {str(e)}")
        return {'status': 'error', 'error': str(e)}
