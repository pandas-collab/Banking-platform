if html_body:
            html_part = MIMEText(html_body, 'html', 'utf-8')
            message.attach(html_part)
        
        # Add attachments if provided
        if attachments:
            for attachment in attachments:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment['content'])
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {attachment["filename"]}'
                )
                message.attach(part)
        
        # Create SMTP connection with SSL/TLS
        context = ssl.create_default_context()
        
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            if settings.SMTP_TLS:
                server.starttls(context=context)
            
            if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            
            # Send email
            server.send_message(message)
            
        # Update notification status if provided
        if notification_id:
            update_notification_status.delay(notification_id, 'delivered')
        
        logger.info(f"Email sent successfully to {recipient_email}")
        
        return {
            'status': 'success',
            'recipient': recipient_email,
            'subject': subject,
            'sent_at': datetime.utcnow().isoformat(),
            'message_id': message.get('Message-ID')
        }
        
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error sending email to {recipient_email}: {str(e)}")
        
        # Update notification status if provided
        if notification_id:
            update_notification_status.delay(notification_id, 'failed', str(e))
        
        # Retry for recoverable SMTP errors
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying email send to {recipient_email} (attempt {self.request.retries + 1})")
            raise self.retry(countdown=60 * (2 ** self.request.retries))
        
        raise EmailDeliveryError(f"Failed to send email after {self.max_retries} attempts: {str(e)}")
        
    except Exception as e:
        logger.error(f"Unexpected error sending email to {recipient_email}: {str(e)}")
        
        if notification_id:
            update_notification_status.delay(notification_id, 'failed', str(e))
        
        raise EmailDeliveryError(f"Unexpected error sending email: {str(e)}")

@celery_app.task
def send_bulk_email_task(
    recipients: List[str],
    subject: str,
    body: str,
    html_body: Optional[str] = None,
    sender_email: Optional[str] = None
) -> Dict[str, Any]:
    """
    Send bulk emails to multiple recipients
    
    Args:
        recipients: List of recipient email addresses
        subject: Email subject line
        body: Plain text email body
        html_body: Optional HTML email body
        sender_email: Optional custom sender email
    
    Returns:
        Dict with bulk delivery results
    """
    try:
        results = {
            'total': len(recipients),
            'successful': 0,
            'failed': 0,
            'failures': []
        }
        
        for recipient in recipients:
            try:
                send_email_task.delay(
                    recipient_email=recipient,
                    subject=subject,
                    body=body,
                    html_body=html_body,
                    sender_email=sender_email
                )
                results['successful'] += 1
                
            except Exception as e:
                results['failed'] += 1
                results['failures'].append({
                    'recipient': recipient,
                    'error': str(e)
                })
                logger.error(f"Failed to queue email for {recipient}: {str(e)}")
        
        logger.info(f"Bulk email queued: {results['successful']}/{results['total']} successful")
        return results
        
    except Exception as e:
        logger.error(f"Error in bulk email task: {str(e)}")
        raise

@celery_app.task
def send_templated_email_task(
    recipient_email: str,
    template_name: str,
    template_data: Dict[str, Any],
    subject_template: Optional[str] = None,
    sender_email: Optional[str] = None,
    notification_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Send email using a template with dynamic data
    
    Args:
        recipient_email: Email address of recipient
        template_name: Name of email template to use
        template_data: Data to populate template variables
        subject_template: Optional subject template string
        sender_email: Optional custom sender email
        notification_id: Optional notification record ID for tracking
    
    Returns:
        Dict with delivery status and details
    """
    try:
        # Load email templates
        template_path = os.path.join(settings.EMAIL_TEMPLATES_DIR, f"{template_name}.html")
        text_template_path = os.path.join(settings.EMAIL_TEMPLATES_DIR, f"{template_name}.txt")
        
        html_body = None
        body = ""
        
        # Load HTML template if exists
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template = Template(f.read())
                html_body = template.render(**template_data)
        
        # Load text template if exists
        if os.path.exists(text_template_path):
            with open(text_template_path, 'r', encoding='utf-8') as f:
                template = Template(f.read())
                body = template.render(**template_data)
        else:
            # Fallback to basic text if no template
            body = f"Template: {template_name}"
        
        # Render subject if template provided
        subject = template_name.replace('_', ' ').title()
        if subject_template:
            subject_tmpl = Template(subject_template)
            subject = subject_tmpl.render(**template_data)
        
        # Send the templated email
        return send_email_task(
            recipient_email=recipient_email,
            subject=subject,
            body=body,
            html_body=html_body,
            sender_email=sender_email,
            notification_id=notification_id
        )
        
    except FileNotFoundError as e:
        logger.error(f"Email template not found: {template_name}")
        raise EmailDeliveryError(f"Email template not found: {template_name}")
        
    except Exception as e:
        logger.error(f"Error in templated email task: {str(e)}")
        raise EmailDeliveryError(f"Error processing email template: {str(e)}")

@celery_app.task
def send_welcome_email_task(user_id: int) -> Dict[str, Any]:
    """
    Send welcome email to new user
    
    Args:
        user_id: ID of the user to send welcome email to
    
    Returns:
        Dict with delivery status and details
    """
    try:
        db = next(get_db())
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError(f"User with ID {user_id} not found")
        
        template_data = {
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'app_name': settings.APP_NAME,
            'support_email': settings.SUPPORT_EMAIL
        }
        
        return send_templated_email_task(
            recipient_email=user.email,
            template_name='welcome',
            template_data=template_data,
            subject_template='Welcome to {{ app_name }}!'
        )
        
    except Exception as e:
        logger.error(f"Error sending welcome email to user {user_id}: {str(e)}")
        raise

@celery_app.task
def send_password_reset_email_task(
    user_id: int,
    reset_token: str,
    reset_url: str
) -> Dict[str, Any]:
    """
    Send password reset email with token
    
    Args:
        user_id: ID of the user requesting password reset
        reset_token: Password reset token
        reset_url: URL for password reset form
    
    Returns:
        Dict with delivery status and details
    """
    try:
        db = next(get_db())
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError(f"User with ID {user_id} not found")
        
        template_data = {
            'first_name': user.first_name,
            'reset_url': f"{reset_url}?token={reset_token}",
            'app_name': settings.APP_NAME,
            'token_expiry_hours': 24
        }
        
        return send_templated_email_task(
            recipient_email=user.email,
            template_name='password_reset',
            template_data=template_data,
            subject_template='Password Reset Request - {{ app_name }}'
        )
        
    except Exception as e:
        logger.error(f"Error sending password reset email to user {user_id}: {str(e)}")
        raise

@celery_app.task
def send_transaction_notification_email_task(
    customer_id: int,
    transaction_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Send transaction notification email to customer
    
    Args:
        customer_id: ID of the customer
        transaction_data: Transaction details for email
    
    Returns:
        Dict with delivery status and details
    """
    try:
        db = next(get_db())
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        
        if not customer:
            raise ValueError(f"Customer with ID {customer_id} not found")
        
        template_data = {
            'customer_name': f"{customer.first_name} {customer.last_name}",
            'transaction_type': transaction_data.get('type'),
            'amount': transaction_data.get('amount'),
            'account_number': transaction_data.get('account_number'),
            'transaction_date': transaction_data.get('created_at'),
            'reference_number': transaction_data.get('reference'),
            'app_name': settings.APP_NAME
        }
        
        return send_templated_email_task(
            recipient_email=customer.email,
            template_name='transaction_notification',
            template_data=template_data,
            subject_template='Transaction Notification - {{ app_name }}'
        )
        
    except Exception as e:
        logger.error(f"Error sending transaction email to customer {customer_id}: {str(e)}")
        raise

@celery_app.task
def update_notification_status(
    notification_id: int,
    status: str,
    error_message: Optional[str] = None
) -> bool:
    """
    Update notification delivery status in database
    
    Args:
        notification_id: ID of notification record
        status: New status (delivered, failed, pending)
        error_message: Optional error message for failed deliveries
    
    Returns:
        Boolean indicating success
    """
    try:
        db = next(get_db())
        notification = db.query(Notification).filter(Notification.id == notification_id).first()
        
        if notification:
            notification.status = status
            notification.updated_at = datetime.utcnow()
            
            if error_message:
                notification.error_message = error_message
            
            if status == 'delivered':
                notification.delivered_at = datetime.utcnow()
            
            db.commit()
            logger.info(f"Updated notification {notification_id} status to {status}")
            return True
        else:
            logger.warning(f"Notification {notification_id} not found")
            return False
            
    except Exception as e:
        logger.error(f"Error updating notification {notification_id}: {str(e)}")
        return False

@celery_app.task
def cleanup_old_email_logs_task() -> Dict[str, Any]:
    """
    Clean up old email delivery logs
    
    Returns:
        Dict with cleanup results
    """
    try:
        from datetime import timedelta
        
        db = next(get_db())
        cutoff_date = datetime.utcnow() - timedelta(days=settings.EMAIL_LOG_RETENTION_DAYS)
        
        # Delete old notification records
        deleted_count = db.query(Notification).filter(
            Notification.created_at < cutoff_date,
            Notification.channel == 'email'
        ).delete()
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted_count} old email notification records")
        
        return {
            'status': 'success',
            'deleted_records': deleted_count,
            'cutoff_date': cutoff_date.isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up email logs: {str(e)}")
        raise