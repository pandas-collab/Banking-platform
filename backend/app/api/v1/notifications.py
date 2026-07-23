user_id=current_user.id,
skip=skip,
limit=limit,
read_status=read_status,
notification_type=notification_type

total_count = notification_service.count_user_notifications(
user_id=current_user.id,
read_status=read_status,
notification_type=notification_type
)

unread_count = notification_service.count_user_notifications(
user_id=current_user.id,
read_status=False
)

return NotificationListResponse(
notifications=[NotificationResponse.from_orm(n) for n in notifications],
total_count=total_count,
unread_count=unread_count,
page=skip // limit + 1,
total_pages=(total_count + limit - 1) // limit
)

except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to retrieve notifications: {str(e)}"
)

@router.get("/unread-count")
async def get_unread_count(
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Get count of unread notifications for the current user."""
try:
notification_service = NotificationService(db)

unread_count = notification_service.count_user_notifications(
user_id=current_user.id,
read_status=False
)

return {"unread_count": unread_count}

except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to get unread count: {str(e)}"
)

@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
notification_id: int,
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Get a specific notification by ID."""
try:
notification_service = NotificationService(db)

notification = notification_service.get_notification(
notification_id=notification_id,
user_id=current_user.id
)

if not notification:
raise HTTPException(
status_code=status.HTTP_404_NOT_FOUND,
detail="Notification not found"
)

return NotificationResponse.from_orm(notification)

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to retrieve notification: {str(e)}"
)

@router.put("/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_as_read(
notification_id: int,
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Mark a notification as read."""
try:
notification_service = NotificationService(db)

notification = notification_service.mark_as_read(
notification_id=notification_id,
user_id=current_user.id
)

if not notification:
raise HTTPException(
status_code=status.HTTP_404_NOT_FOUND,
detail="Notification not found"
)

return NotificationResponse.from_orm(notification)

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to mark notification as read: {str(e)}"
)

@router.put("/mark-all-read")
async def mark_all_notifications_as_read(
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Mark all unread notifications as read for the current user."""
try:
notification_service = NotificationService(db)

updated_count = notification_service.mark_all_as_read(user_id=current_user.id)

return {"message": f"Marked {updated_count} notifications as read"}

except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to mark all notifications as read: {str(e)}"
)

@router.delete("/{notification_id}")
async def delete_notification(
notification_id: int,
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Delete a specific notification."""
try:
notification_service = NotificationService(db)

success = notification_service.delete_notification(
notification_id=notification_id,
user_id=current_user.id
)

if not success:
raise HTTPException(
status_code=status.HTTP_404_NOT_FOUND,
detail="Notification not found"
)

return {"message": "Notification deleted successfully"}

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to delete notification: {str(e)}"
)

@router.delete("/")
async def delete_read_notifications(
older_than_days: int = Query(30, ge=1, description="Delete read notifications older than N days"),
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Delete read notifications older than specified days."""
try:
notification_service = NotificationService(db)

cutoff_date = datetime.utcnow() - timedelta(days=older_than_days)
deleted_count = notification_service.delete_old_read_notifications(
user_id=current_user.id,
cutoff_date=cutoff_date
)

return {"message": f"Deleted {deleted_count} old notifications"}

except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to delete old notifications: {str(e)}"
)

@router.get("/settings", response_model=NotificationSettings)
async def get_notification_settings(
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Get notification preferences for the current user."""
try:
notification_service = NotificationService(db)

settings = notification_service.get_user_notification_settings(
user_id=current_user.id
)

return NotificationSettings.from_orm(settings)

except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to retrieve notification settings: {str(e)}"
)

@router.put("/settings", response_model=NotificationSettings)
async def update_notification_settings(
settings_update: NotificationSettingsUpdate,
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Update notification preferences for the current user."""
try:
notification_service = NotificationService(db)

settings = notification_service.update_user_notification_settings(
user_id=current_user.id,
settings_data=settings_update.dict(exclude_unset=True)
)

return NotificationSettings.from_orm(settings)

except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to update notification settings: {str(e)}"
)

@router.post("/test-email")
async def test_email_notification(
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Send a test email notification to the current user."""
try:
email_service = EmailService()

success = await email_service.send_test_email(
to_email=current_user.email,
user_name=current_user.full_name or current_user.email
)

if not success:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail="Failed to send test email"
)

return {"message": "Test email sent successfully"}

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to send test email: {str(e)}"
)

@router.post("/test-sms")
async def test_sms_notification(
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Send a test SMS notification to the current user."""
try:
if not current_user.phone:
raise HTTPException(
status_code=status.HTTP_400_BAD_REQUEST,
detail="No phone number configured for SMS testing"
)

sms_service = SMSService()

success = await sms_service.send_test_sms(
to_phone=current_user.phone,
user_name=current_user.full_name or "User"
)

if not success:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail="Failed to send test SMS"
)

return {"message": "Test SMS sent successfully"}

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to send test SMS: {str(e)}"
)

@router.post("/send", response_model=NotificationResponse)
async def send_notification(
notification_data: NotificationCreate,
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Send a custom notification (admin only)."""
try:
if not current_user.is_admin:
raise HTTPException(
status_code=status.HTTP_403_FORBIDDEN,
detail="Only administrators can send custom notifications"
)

notification_service = NotificationService(db)

notification = await notification_service.create_and_send_notification(
notification_data=notification_data.dict(),
sender_id=current_user.id
)

return NotificationResponse.from_orm(notification)

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to send notification: {str(e)}"
)

@router.post("/send-bulk")
async def send_bulk_notification(
bulk_data: BulkNotificationCreate,
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Send notifications to multiple users (admin only)."""
try:
if not current_user.is_admin:
raise HTTPException(
status_code=status.HTTP_403_FORBIDDEN,
detail="Only administrators can send bulk notifications"
)

notification_service = NotificationService(db)

sent_count = await notification_service.send_bulk_notification(
notification_data=bulk_data.dict(),
sender_id=current_user.id
)

return {
"message": f"Bulk notification queued for {sent_count} recipients",
"recipients_count": sent_count
}

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to send bulk notification: {str(e)}"
)

@router.get("/templates/")
async def get_notification_templates(
db: Session = Depends(get_db),
current_user: User = Depends(get_current_user)
):
"""Get available notification templates (admin only)."""
try:
if not current_user.is_admin:
raise HTTPException(
status_code=status.HTTP_403_FORBIDDEN,
detail="Only administrators can access notification templates"
)

notification_service = NotificationService(db)
templates = notification_service.get_notification_templates()

return {"templates": templates}

except HTTPException:
raise
except Exception as e:
raise HTTPException(
status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
detail=f"Failed to retrieve templates: {str(e)}"
)