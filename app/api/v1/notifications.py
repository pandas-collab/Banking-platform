if unread_only:
            filters["is_read"] = False
        if notification_type:
            filters["type"] = notification_type
        if start_date:
            filters["start_date"] = start_date
        if end_date:
            filters["end_date"] = end_date

        notifications = crud_notification.get_user_notifications(
            db=db,
            user_id=current_user.id,
            skip=skip,
            limit=limit,
            filters=filters
        )
        
        return notifications
    except Exception as e:
        logger.error(f"Error retrieving notifications for user {current_user.id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve notifications"
        )


@router.get("/unread-count")
async def get_unread_count(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get the count of unread notifications for the current user.
    """
    try:
        count = crud_notification.get_unread_count(db=db, user_id=current_user.id)
        return {"unread_count": count}
    except Exception as e:
        logger.error(f"Error getting unread count for user {current_user.id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get unread count"
        )


@router.patch("/{notification_id}/mark-read")
async def mark_notification_read(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    notification_id: int = Path(..., gt=0)
):
    """
    Mark a specific notification as read.
    """
    try:
        notification = crud_notification.get_by_id(db=db, id=notification_id)
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        if notification.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access this notification"
            )
        
        updated_notification = crud_notification.mark_as_read(
            db=db, notification_id=notification_id
        )
        
        return {"message": "Notification marked as read", "notification": updated_notification}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marking notification {notification_id} as read: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark notification as read"
        )


@router.patch("/mark-all-read")
async def mark_all_notifications_read(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mark all notifications as read for the current user.
    """
    try:
        updated_count = crud_notification.mark_all_as_read(
            db=db, user_id=current_user.id
        )
        
        return {
            "message": f"Marked {updated_count} notifications as read",
            "updated_count": updated_count
        }
    except Exception as e:
        logger.error(f"Error marking all notifications as read for user {current_user.id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark all notifications as read"
        )


@router.delete("/{notification_id}")
async def delete_notification(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    notification_id: int = Path(..., gt=0)
):
    """
    Delete a specific notification.
    """
    try:
        notification = crud_notification.get_by_id(db=db, id=notification_id)
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        if notification.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this notification"
            )
        
        crud_notification.delete(db=db, id=notification_id)
        
        return {"message": "Notification deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting notification {notification_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete notification"
        )


@router.get("/preferences", response_model=NotificationPreferences)
async def get_notification_preferences(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get notification preferences for the current user.
    """
    try:
        preferences = crud_notification.get_user_preferences(
            db=db, user_id=current_user.id
        )
        return preferences
    except Exception as e:
        logger.error(f"Error getting preferences for user {current_user.id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get notification preferences"
        )


@router.put("/preferences", response_model=NotificationPreferences)
async def update_notification_preferences(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    preferences_data: NotificationPreferencesUpdate
):
    """
    Update notification preferences for the current user.
    """
    try:
        preferences = crud_notification.update_user_preferences(
            db=db,
            user_id=current_user.id,
            preferences_data=preferences_data
        )
        
        logger.info(f"Updated notification preferences for user {current_user.id}")
        return preferences
    except Exception as e:
        logger.error(f"Error updating preferences for user {current_user.id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update notification preferences"
        )


@router.post("/send", dependencies=[Depends(rate_limit(calls=10, period=60))])
async def send_notification(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    notification_data: NotificationCreate
):
    """
    Send a notification to users (admin only for bulk notifications).
    """
    try:
        # Check if user has permission to send notifications to others
        if notification_data.user_id != current_user.id:
            check_permissions(current_user, ["send_notifications"])
        
        result = await notification_service.send_notification(
            db=db,
            notification_data=notification_data,
            sender_id=current_user.id
        )
        
        return {
            "message": "Notification sent successfully",
            "notification_id": result.get("notification_id"),
            "delivery_status": result.get("delivery_status", {})
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending notification: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send notification"
        )


@router.post("/send-bulk", dependencies=[Depends(rate_limit(calls=5, period=300))])
async def send_bulk_notification(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    bulk_request: BulkNotificationRequest
):
    """
    Send notifications to multiple users (admin only).
    """
    try:
        check_permissions(current_user, ["send_bulk_notifications"])
        
        result = await notification_service.send_bulk_notification(
            db=db,
            bulk_request=bulk_request,
            sender_id=current_user.id
        )
        
        return {
            "message": "Bulk notifications sent",
            "total_sent": result.get("total_sent", 0),
            "failed_count": result.get("failed_count", 0),
            "batch_id": result.get("batch_id")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending bulk notifications: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send bulk notifications"
        )


@router.get("/stats", response_model=NotificationStats)
async def get_notification_stats(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    days: int = Query(30, ge=1, le=365)
):
    """
    Get notification statistics for the current user or system-wide (admin).
    """
    try:
        is_admin = check_permissions(current_user, ["view_notification_stats"], raise_error=False)
        
        if is_admin:
            stats = crud_notification.get_system_stats(db=db, days=days)
        else:
            stats = crud_notification.get_user_stats(
                db=db, user_id=current_user.id, days=days
            )
        
        return stats
    except Exception as e:
        logger.error(f"Error getting notification stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get notification statistics"
        )


@router.post("/test-email")
async def send_test_email(
    *,
    current_user: User = Depends(get_current_user),
    recipient_email: str
):
    """
    Send a test email (admin only).
    """
    try:
        check_permissions(current_user, ["send_test_notifications"])
        
        result = await email_service.send_test_email(recipient_email)
        
        return {
            "message": "Test email sent successfully",
            "recipient": recipient_email,
            "status": result.get("status")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending test email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send test email"
        )


@router.post("/test-sms")
async def send_test_sms(
    *,
    current_user: User = Depends(get_current_user),
    phone_number: str
):
    """
    Send a test SMS (admin only).
    """
    try:
        check_permissions(current_user, ["send_test_notifications"])
        
        result = await sms_service.send_test_sms(phone_number)
        
        return {
            "message": "Test SMS sent successfully",
            "recipient": phone_number,
            "status": result.get("status"),
            "message_id": result.get("message_id")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending test SMS: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send test SMS"
        )


@router.get("/delivery-status/{notification_id}")
async def get_delivery_status(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    notification_id: int = Path(..., gt=0)
):
    """
    Get delivery status for a specific notification.
    """
    try:
        notification = crud_notification.get_by_id(db=db, id=notification_id)
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        # Check if user has permission to view this notification's status
        if notification.user_id != current_user.id:
            check_permissions(current_user, ["view_all_notifications"])
        
        delivery_status = crud_notification.get_delivery_status(
            db=db, notification_id=notification_id
        )
        
        return {
            "notification_id": notification_id,
            "delivery_status": delivery_status
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting delivery status for notification {notification_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get delivery status"
        )


@router.post("/resend/{notification_id}")
async def resend_notification(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    notification_id: int = Path(..., gt=0)
):
    """
    Resend a failed notification (admin only).
    """
    try:
        check_permissions(current_user, ["resend_notifications"])
        
        notification = crud_notification.get_by_id(db=db, id=notification_id)
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        result = await notification_service.resend_notification(
            db=db,
            notification_id=notification_id,
            resend_by=current_user.id
        )
        
        return {
            "message": "Notification resent successfully",
            "notification_id": notification_id,
            "new_delivery_status": result.get("delivery_status")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resending notification {notification_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resend notification"
        )