if not sms_service.validate_phone_number(recipient):
            error_msg = f"Invalid phone number format: {recipient}"
            logger.error(error_msg)
            
            if notification_id:
                _update_notification_status(notification_id, NotificationStatus.FAILED, error_msg)
            
            return {
                "success": False,
                "error": error_msg,
                "recipient": recipient,
                "notification_id": notification_id
            }
        
        # Send SMS
        result = sms_service.send_sms(
            to=recipient,
            message=message,
            **kwargs
        )
        
        if result.get("success"):
            logger.info(f"SMS sent successfully to {recipient}")
            
            if notification_id:
                _update_notification_status(
                    notification_id, 
                    NotificationStatus.SENT,
                    f"SMS delivered to {recipient}",
                    result.get("message_id")
                )
            
            return {
                "success": True,
                "message_id": result.get("message_id"),
                "recipient": recipient,
                "notification_id": notification_id,
                "sent_at": datetime.utcnow().isoformat()
            }
        else:
            error_msg = result.get("error", "Unknown SMS sending error")
            logger.error(f"Failed to send SMS to {recipient}: {error_msg}")
            
            if notification_id:
                _update_notification_status(notification_id, NotificationStatus.FAILED, error_msg)
            
            # Retry on certain failures
            if "rate_limit" in error_msg.lower() or "temporary" in error_msg.lower():
                raise self.retry(countdown=60 * (self.request.retries + 1))
            
            return {
                "success": False,
                "error": error_msg,
                "recipient": recipient,
                "notification_id": notification_id
            }
    
    except Exception as exc:
        error_msg = f"SMS task failed: {str(exc)}"
        logger.error(f"Error in send_sms_task: {error_msg}\n{traceback.format_exc()}")
        
        if notification_id:
            _update_notification_status(notification_id, NotificationStatus.FAILED, error_msg)
        
        # Retry on certain exceptions
        if self.request.retries < self.max_retries:
            if "connection" in str(exc).lower() or "timeout" in str(exc).lower():
                raise self.retry(countdown=60 * (self.request.retries + 1))
        
        return {
            "success": False,
            "error": error_msg,
            "recipient": recipient,
            "notification_id": notification_id
        }


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_bulk_sms_task(self, recipients: List[str], message: str, notification_ids: Optional[List[int]] = None, **kwargs) -> Dict[str, Any]:
    """
    Send bulk SMS messages task.
    
    Args:
        recipients: List of phone numbers to send SMS to
        message: SMS message content
        notification_ids: Optional list of notification IDs for tracking
        **kwargs: Additional parameters for SMS sending
    
    Returns:
        Dict containing bulk task results
    """
    try:
        logger.info(f"Sending bulk SMS to {len(recipients)} recipients")
        
        # Initialize SMS service
        sms_service = SMSService()
        
        results = {
            "total": len(recipients),
            "successful": 0,
            "failed": 0,
            "results": [],
            "started_at": datetime.utcnow().isoformat()
        }
        
        # Process each recipient
        for idx, recipient in enumerate(recipients):
            notification_id = notification_ids[idx] if notification_ids and idx < len(notification_ids) else None
            
            try:
                # Validate phone number
                if not sms_service.validate_phone_number(recipient):
                    error_msg = f"Invalid phone number format: {recipient}"
                    logger.warning(error_msg)
                    
                    if notification_id:
                        _update_notification_status(notification_id, NotificationStatus.FAILED, error_msg)
                    
                    results["failed"] += 1
                    results["results"].append({
                        "recipient": recipient,
                        "success": False,
                        "error": error_msg,
                        "notification_id": notification_id
                    })
                    continue
                
                # Send SMS
                result = sms_service.send_sms(
                    to=recipient,
                    message=message,
                    **kwargs
                )
                
                if result.get("success"):
                    results["successful"] += 1
                    
                    if notification_id:
                        _update_notification_status(
                            notification_id,
                            NotificationStatus.SENT,
                            f"SMS delivered to {recipient}",
                            result.get("message_id")
                        )
                    
                    results["results"].append({
                        "recipient": recipient,
                        "success": True,
                        "message_id": result.get("message_id"),
                        "notification_id": notification_id
                    })
                else:
                    results["failed"] += 1
                    error_msg = result.get("error", "Unknown SMS sending error")
                    
                    if notification_id:
                        _update_notification_status(notification_id, NotificationStatus.FAILED, error_msg)
                    
                    results["results"].append({
                        "recipient": recipient,
                        "success": False,
                        "error": error_msg,
                        "notification_id": notification_id
                    })
                
                # Add small delay between messages to avoid rate limiting
                if idx < len(recipients) - 1:
                    import time
                    time.sleep(0.1)
            
            except Exception as recipient_exc:
                logger.error(f"Error sending SMS to {recipient}: {str(recipient_exc)}")
                results["failed"] += 1
                
                if notification_id:
                    _update_notification_status(notification_id, NotificationStatus.FAILED, str(recipient_exc))
                
                results["results"].append({
                    "recipient": recipient,
                    "success": False,
                    "error": str(recipient_exc),
                    "notification_id": notification_id
                })
        
        results["completed_at"] = datetime.utcnow().isoformat()
        
        logger.info(f"Bulk SMS completed: {results['successful']} successful, {results['failed']} failed")
        
        return results
    
    except Exception as exc:
        error_msg = f"Bulk SMS task failed: {str(exc)}"
        logger.error(f"Error in send_bulk_sms_task: {error_msg}\n{traceback.format_exc()}")
        
        # Update all notification statuses to failed
        if notification_ids:
            for notification_id in notification_ids:
                _update_notification_status(notification_id, NotificationStatus.FAILED, error_msg)
        
        # Retry on certain exceptions
        if self.request.retries < self.max_retries:
            if "connection" in str(exc).lower() or "timeout" in str(exc).lower():
                raise self.retry(countdown=60 * (self.request.retries + 1))
        
        return {
            "total": len(recipients),
            "successful": 0,
            "failed": len(recipients),
            "error": error_msg,
            "results": []
        }


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_otp_sms_task(self, recipient: str, otp_code: str, customer_id: Optional[int] = None, **kwargs) -> Dict[str, Any]:
    """
    Send OTP SMS message task.
    
    Args:
        recipient: Phone number to send OTP SMS to
        otp_code: OTP code to send
        customer_id: Optional customer ID for personalization
        **kwargs: Additional parameters
    
    Returns:
        Dict containing task result
    """
    try:
        logger.info(f"Sending OTP SMS to {recipient} for customer_id: {customer_id}")
        
        # Get customer name if available
        customer_name = ""
        if customer_id:
            try:
                db = next(get_db())
                customer = crud_customer.get(db, id=customer_id)
                if customer:
                    customer_name = f" {customer.first_name}" if customer.first_name else ""
                db.close()
            except Exception as e:
                logger.warning(f"Could not fetch customer details: {str(e)}")
        
        # Format OTP message
        message = f"Dear{customer_name}, your OTP code is: {otp_code}. This code expires in 10 minutes. Do not share this code with anyone."
        
        # Send SMS using the regular SMS task
        result = send_sms_task.apply(
            args=[recipient, message],
            kwargs=kwargs
        )
        
        task_result = result.get()
        
        if task_result.get("success"):
            logger.info(f"OTP SMS sent successfully to {recipient}")
            return {
                "success": True,
                "message_id": task_result.get("message_id"),
                "recipient": recipient,
                "customer_id": customer_id,
                "sent_at": datetime.utcnow().isoformat()
            }
        else:
            error_msg = task_result.get("error", "Failed to send OTP SMS")
            logger.error(f"Failed to send OTP SMS to {recipient}: {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "recipient": recipient,
                "customer_id": customer_id
            }
    
    except Exception as exc:
        error_msg = f"OTP SMS task failed: {str(exc)}"
        logger.error(f"Error in send_otp_sms_task: {error_msg}\n{traceback.format_exc()}")
        
        # Retry on certain exceptions
        if self.request.retries < self.max_retries:
            if "connection" in str(exc).lower() or "timeout" in str(exc).lower():
                raise self.retry(countdown=30 * (self.request.retries + 1))
        
        return {
            "success": False,
            "error": error_msg,
            "recipient": recipient,
            "customer_id": customer_id
        }


@celery_app.task(bind=True, max_retries=2, default_retry_delay=300)
def process_scheduled_sms_task(self) -> Dict[str, Any]:
    """
    Process scheduled SMS notifications.
    
    Returns:
        Dict containing processing results
    """
    try:
        logger.info("Processing scheduled SMS notifications")
        
        db = next(get_db())
        
        # Get pending SMS notifications scheduled for now or earlier
        notifications = crud_notification.get_scheduled_sms_notifications(db)
        
        results = {
            "total": len(notifications),
            "processed": 0,
            "failed": 0,
            "processed_at": datetime.utcnow().isoformat()
        }
        
        for notification in notifications:
            try:
                # Extract SMS details
                content = json.loads(notification.content) if isinstance(notification.content, str) else notification.content
                message = content.get("message", "")
                recipient = content.get("recipient", notification.recipient)
                
                if not recipient or not message:
                    logger.warning(f"Invalid SMS notification data for ID {notification.id}")
                    crud_notification.update(
                        db,
                        db_obj=notification,
                        obj_in={"status": NotificationStatus.FAILED, "error_message": "Invalid SMS data"}
                    )
                    results["failed"] += 1
                    continue
                
                # Send SMS
                task_result = send_sms_task.apply(
                    args=[recipient, message, notification.id]
                )
                
                if task_result.get().get("success"):
                    results["processed"] += 1
                    logger.info(f"Scheduled SMS notification {notification.id} sent successfully")
                else:
                    results["failed"] += 1
                    logger.error(f"Failed to send scheduled SMS notification {notification.id}")
            
            except Exception as notification_exc:
                logger.error(f"Error processing SMS notification {notification.id}: {str(notification_exc)}")
                results["failed"] += 1
                
                crud_notification.update(
                    db,
                    db_obj=notification,
                    obj_in={"status": NotificationStatus.FAILED, "error_message": str(notification_exc)}
                )
        
        db.close()
        
        logger.info(f"Scheduled SMS processing completed: {results['processed']} processed, {results['failed']} failed")
        
        return results
    
    except Exception as exc:
        error_msg = f"Scheduled SMS processing failed: {str(exc)}"
        logger.error(f"Error in process_scheduled_sms_task: {error_msg}\n{traceback.format_exc()}")
        
        if self.request.retries < self.max_retries:
            raise self.retry(countdown=300 * (self.request.retries + 1))
        
        return {
            "total": 0,
            "processed": 0,
            "failed": 0,
            "error": error_msg
        }


def _update_notification_status(notification_id: int, status: NotificationStatus, message: str, external_id: Optional[str] = None) -> None:
    """
    Update notification status in database.
    
    Args:
        notification_id: Notification ID to update
        status: New notification status
        message: Status message
        external_id: External service message ID
    """
    try:
        db = next(get_db())
        
        notification = crud_notification.get(db, id=notification_id)
        if notification:
            update_data = {
                "status": status,
                "sent_at": datetime.utcnow() if status == NotificationStatus.SENT else None,
                "error_message": message if status == NotificationStatus.FAILED else None
            }
            
            if external_id:
                # Store external ID in metadata
                metadata = notification.metadata or {}
                metadata["external_message_id"] = external_id
                update_data["metadata"] = metadata
            
            crud_notification.update(db, db_obj=notification, obj_in=update_data)
        
        db.close()
    
    except Exception as e:
        logger.error(f"Failed to update notification status for ID {notification_id}: {str(e)}")