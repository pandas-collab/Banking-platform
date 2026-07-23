if scheduled_at:
    scheduled_datetime = datetime.fromisoformat(scheduled_at)
if scheduled_datetime > datetime.utcnow():
    logger.info(f"SMS task {task_id} scheduled for {scheduled_at}")
raise self.retry(eta=scheduled_datetime)

# Validate phone number format
if not _validate_phone_number(recipient_phone):
error_msg = f"Invalid phone number format: {recipient_phone}"
logger.error(error_msg)
_log_sms_notification(
db, customer_id, recipient_phone, message, "failed", 
error_msg, template_name, task_id
)
return {"status": "failed", "error": error_msg, "task_id": task_id}

# Render message from template if provided
final_message = message
if template_name and template_data:
try:
final_message = sms_service.render_template(template_name, template_data)
except Exception as e:
logger.error(f"Template rendering failed for {template_name}: {str(e)}")
final_message = message  # Fallback to original message

# Check message length limits
if len(final_message) > 1600:  # Standard SMS limit with concatenation
error_msg = "Message exceeds maximum length limit"
logger.error(error_msg)
_log_sms_notification(
db, customer_id, recipient_phone, final_message, "failed", 
error_msg, template_name, task_id
)
return {"status": "failed", "error": error_msg, "task_id": task_id}

# Send SMS
result = sms_service.send_sms(
recipient_phone=recipient_phone,
message=final_message,
priority=priority
)

if result.get("success"):
logger.info(f"SMS sent successfully to {recipient_phone}")
_log_sms_notification(
db, customer_id, recipient_phone, final_message, "sent", 
None, template_name, task_id, result.get("message_id")
)
return {
"status": "sent",
"message_id": result.get("message_id"),
"task_id": task_id,
"recipient": recipient_phone
}
else:
error_msg = result.get("error", "Unknown SMS sending error")
logger.error(f"SMS sending failed: {error_msg}")
_log_sms_notification(
db, customer_id, recipient_phone, final_message, "failed", 
error_msg, template_name, task_id
)

# Retry on temporary failures
if result.get("retry", False):
raise self.retry(countdown=60 * (self.request.retries + 1))

return {"status": "failed", "error": error_msg, "task_id": task_id}

except self.retry as retry_exc:
logger.info(f"Retrying SMS task {task_id} (attempt {self.request.retries + 1})")
_log_sms_notification(
db, customer_id, recipient_phone, message, "retrying", 
f"Retry attempt {self.request.retries + 1}", template_name, task_id
)
raise retry_exc

except Exception as e:
error_msg = f"Unexpected error in SMS task: {str(e)}"
logger.error(error_msg)
_log_sms_notification(
db, customer_id, recipient_phone, message, "failed", 
error_msg, template_name, task_id
)

# Retry on unexpected errors
if self.request.retries < self.max_retries:
raise self.retry(countdown=120 * (self.request.retries + 1))

return {"status": "failed", "error": error_msg, "task_id": task_id}

finally:
db.close()

@celery_app.task
def send_bulk_sms_task(
recipients: List[Dict[str, Any]],
message: str,
template_name: Optional[str] = None,
priority: str = "normal"
) -> Dict[str, Any]:
"""
Send bulk SMS messages task.

Args:
recipients: List of recipient dictionaries with phone and optional data
message: Base SMS message content
template_name: Optional SMS template name
priority: Message priority

Returns:
Dict containing bulk send results
"""
task_id = celery_app.current_task.request.id
logger.info(f"Starting bulk SMS task {task_id} for {len(recipients)} recipients")

results = {
"task_id": task_id,
"total_recipients": len(recipients),
"successful": 0,
"failed": 0,
"details": []
}

try:
for recipient_data in recipients:
phone = recipient_data.get("phone")
customer_id = recipient_data.get("customer_id")
template_data = recipient_data.get("template_data", {})

if not phone:
results["failed"] += 1
results["details"].append({
"phone": None,
"status": "failed",
"error": "Missing phone number"
})
continue

# Send individual SMS asynchronously
try:
send_sms_task.delay(
recipient_phone=phone,
message=message,
customer_id=customer_id,
template_name=template_name,
template_data=template_data,
priority=priority
)
results["successful"] += 1
results["details"].append({
"phone": phone,
"status": "queued"
})
except Exception as e:
results["failed"] += 1
results["details"].append({
"phone": phone,
"status": "failed",
"error": str(e)
})

logger.info(f"Bulk SMS task {task_id} completed: {results['successful']} queued, {results['failed']} failed")
return results

except Exception as e:
error_msg = f"Bulk SMS task failed: {str(e)}"
logger.error(error_msg)
results["error"] = error_msg
return results

@celery_app.task
def send_otp_sms_task(
customer_id: int,
phone_number: str,
otp_code: str,
purpose: str = "verification"
) -> Dict[str, Any]:
"""
Send OTP SMS message task.

Args:
customer_id: Customer ID
phone_number: Phone number to send OTP to
otp_code: OTP code to send
purpose: Purpose of OTP (verification, login, transaction, etc.)

Returns:
Dict containing OTP send result
"""
template_data = {
"otp_code": otp_code,
"purpose": purpose.title(),
"expires_in": "10 minutes"
}

message = f"Your {purpose} OTP code is: {otp_code}. This code will expire in 10 minutes. Do not share this code with anyone."

return send_sms_task.delay(
recipient_phone=phone_number,
message=message,
customer_id=customer_id,
template_name="otp_sms",
template_data=template_data,
priority="high"
)

@celery_app.task
def send_transaction_alert_sms_task(
customer_id: int,
phone_number: str,
transaction_data: Dict[str, Any]
) -> Dict[str, Any]:
"""
Send transaction alert SMS task.

Args:
customer_id: Customer ID
phone_number: Phone number to send alert to
transaction_data: Transaction details

Returns:
Dict containing alert send result
"""
template_data = {
"amount": transaction_data.get("amount"),
"transaction_type": transaction_data.get("type"),
"account_number": transaction_data.get("account_number", "****"),
"balance": transaction_data.get("balance"),
"timestamp": transaction_data.get("timestamp")
}

transaction_type = transaction_data.get("type", "transaction")
amount = transaction_data.get("amount", "N/A")

message = f"Transaction Alert: {transaction_type.title()} of ${amount} on your account. Current balance: ${template_data.get('balance', 'N/A')}."

return send_sms_task.delay(
recipient_phone=phone_number,
message=message,
customer_id=customer_id,
template_name="transaction_alert_sms",
template_data=template_data,
priority="high"
)

@celery_app.task
def send_account_status_sms_task(
customer_id: int,
phone_number: str,
status_data: Dict[str, Any]
) -> Dict[str, Any]:
"""
Send account status change SMS task.

Args:
customer_id: Customer ID
phone_number: Phone number to send status update to
status_data: Account status details

Returns:
Dict containing status SMS result
"""
template_data = {
"account_number": status_data.get("account_number", "****"),
"old_status": status_data.get("old_status"),
"new_status": status_data.get("new_status"),
"reason": status_data.get("reason", "Administrative update"),
"contact_number": settings.SUPPORT_PHONE
}

message = f"Account Status Update: Your account {template_data['account_number']} status has changed to {template_data['new_status']}. For questions, call {template_data['contact_number']}."

return send_sms_task.delay(
recipient_phone=phone_number,
message=message,
customer_id=customer_id,
template_name="account_status_sms",
template_data=template_data,
priority="high"
)

@celery_app.task
def cleanup_old_sms_notifications_task() -> Dict[str, Any]:
"""
Cleanup old SMS notification records task.

Returns:
Dict containing cleanup results
"""
db = next(get_db())

try:
# Delete notifications older than 90 days
cutoff_date = datetime.utcnow() - timedelta(days=90)

deleted_count = notification_crud.delete_old_notifications(
db=db,
notification_type="sms",
cutoff_date=cutoff_date
)

logger.info(f"Cleaned up {deleted_count} old SMS notifications")

return {
"status": "completed",
"deleted_count": deleted_count,
"cutoff_date": cutoff_date.isoformat()
}

except Exception as e:
error_msg = f"SMS notifications cleanup failed: {str(e)}"
logger.error(error_msg)
return {"status": "failed", "error": error_msg}

finally:
db.close()

def _validate_phone_number(phone: str) -> bool:
"""
Validate phone number format.

Args:
phone: Phone number to validate

Returns:
True if valid, False otherwise
"""
import re

if not phone:
return False

# Remove all non-digit characters
digits_only = re.sub(r'\D', '', phone)

# Check if it's a valid length (10-15 digits)
if len(digits_only) < 10 or len(digits_only) > 15:
return False

# Basic pattern validation (international format)
phone_pattern = re.compile(r'^\+?[1-9]\d{9,14}$')
return bool(phone_pattern.match(digits_only))

def _log_sms_notification(
db: Session,
customer_id: Optional[int],
recipient_phone: str,
message: str,
status: str,
error_message: Optional[str] = None,
template_name: Optional[str] = None,
task_id: Optional[str] = None,
provider_message_id: Optional[str] = None
) -> None:
"""
Log SMS notification to database.

Args:
db: Database session
customer_id: Customer ID
recipient_phone: Recipient phone number
message: SMS message content
status: Notification status
error_message: Optional error message
template_name: Optional template name
task_id: Celery task ID
provider_message_id: SMS provider message ID
"""
try:
notification_data = {
"customer_id": customer_id,
"notification_type": "sms",
"recipient": recipient_phone,
"subject": "SMS Notification",
"content": message,
"status": status,
"template_name": template_name,
"error_message": error_message,
"metadata": {
"task_id": task_id,
"provider_message_id": provider_message_id,
"message_length": len(message)
}
}

notification_crud.create_notification(db=db, notification=notification_data)

except Exception as e:
logger.error(f"Failed to log SMS notification: {str(e)}")