loader=FileSystemLoader(str(self.template_dir)),
            autoescape=True
        )
        
        # Thread pool for async email sending
        self.executor = ThreadPoolExecutor(max_workers=5)
        
        # Redis client for rate limiting and tracking
        self.redis_client = get_redis_client()
    
    def _create_smtp_connection(self) -> smtplib.SMTP:
        """Create and configure SMTP connection"""
        try:
            if self.smtp_use_ssl:
                server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port)
            else:
                server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                if self.smtp_use_tls:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
            
            if self.smtp_username and self.smtp_password:
                server.login(self.smtp_username, self.smtp_password)
            
            return server
        except Exception as e:
            logger.error(f"Failed to create SMTP connection: {str(e)}")
            raise
    
    def _create_message(
        self,
        to_email: Union[str, List[str]],
        subject: str,
        html_content: Optional[str] = None,
        text_content: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> MIMEMultipart:
        """Create email message with content and attachments"""
        
        # Ensure to_email is a list
        if isinstance(to_email, str):
            to_email = [to_email]
        
        message = MIMEMultipart('alternative')
        message['From'] = f"{self.from_name} <{self.from_email}>"
        message['To'] = ', '.join(to_email)
        message['Subject'] = subject
        
        if cc:
            message['Cc'] = ', '.join(cc)
        
        # Add text content
        if text_content:
            text_part = MIMEText(text_content, 'plain', 'utf-8')
            message.attach(text_part)
        
        # Add HTML content
        if html_content:
            html_part = MIMEText(html_content, 'html', 'utf-8')
            message.attach(html_part)
        
        # Add attachments
        if attachments:
            for attachment in attachments:
                self._add_attachment(message, attachment)
        
        return message
    
    def _add_attachment(self, message: MIMEMultipart, attachment: Dict[str, Any]):
        """Add attachment to email message"""
        try:
            filename = attachment.get('filename')
            content = attachment.get('content')
            content_type = attachment.get('content_type', 'application/octet-stream')
            
            if not filename or not content:
                logger.warning("Attachment missing filename or content")
                return
            
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(content)
            encoders.encode_base64(part)
            
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            
            message.attach(part)
            
        except Exception as e:
            logger.error(f"Failed to add attachment {attachment.get('filename', 'unknown')}: {str(e)}")
    
    def _send_message(self, message: MIMEMultipart, recipients: List[str]) -> bool:
        """Send email message via SMTP"""
        try:
            with self._create_smtp_connection() as server:
                server.send_message(message, to_addrs=recipients)
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    def send_email(
        self,
        to_email: Union[str, List[str]],
        subject: str,
        html_content: Optional[str] = None,
        text_content: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        track_delivery: bool = True
    ) -> Dict[str, Any]:
        """Send email with optional delivery tracking"""
        
        # Validate inputs
        if not to_email:
            return {"success": False, "error": "No recipient email provided"}
        
        if not subject:
            return {"success": False, "error": "No subject provided"}
        
        if not html_content and not text_content:
            return {"success": False, "error": "No content provided"}
        
        # Normalize recipients
        if isinstance(to_email, str):
            to_email = [to_email]
        
        all_recipients = to_email.copy()
        if cc:
            all_recipients.extend(cc)
        if bcc:
            all_recipients.extend(bcc)
        
        # Check rate limits if Redis is available
        if self.redis_client and track_delivery:
            if not self._check_rate_limit(to_email[0]):
                return {"success": False, "error": "Rate limit exceeded"}
        
        try:
            # Create message
            message = self._create_message(
                to_email=to_email,
                subject=subject,
                html_content=html_content,
                text_content=text_content,
                cc=cc,
                bcc=bcc,
                attachments=attachments
            )
            
            # Send message
            success = self._send_message(message, all_recipients)
            
            # Track delivery if enabled
            if track_delivery and self.redis_client:
                self._track_delivery(to_email[0], subject, success)
            
            if success:
                logger.info(f"Email sent successfully to {', '.join(to_email)}")
                return {"success": True, "message": "Email sent successfully"}
            else:
                return {"success": False, "error": "Failed to send email"}
                
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def send_email_async(
        self,
        to_email: Union[str, List[str]],
        subject: str,
        html_content: Optional[str] = None,
        text_content: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        track_delivery: bool = True
    ) -> Dict[str, Any]:
        """Send email asynchronously"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.send_email,
            to_email,
            subject,
            html_content,
            text_content,
            cc,
            bcc,
            attachments,
            track_delivery
        )
    
    def send_template_email(
        self,
        to_email: Union[str, List[str]],
        template_name: str,
        subject: str,
        context: Dict[str, Any],
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send email using Jinja2 template"""
        
        try:
            # Load and render template
            template = self.jinja_env.get_template(f"{template_name}.html")
            html_content = template.render(**context)
            
            # Try to load text version of template
            text_content = None
            try:
                text_template = self.jinja_env.get_template(f"{template_name}.txt")
                text_content = text_template.render(**context)
            except Exception:
                # Text template is optional
                pass
            
            return self.send_email(
                to_email=to_email,
                subject=subject,
                html_content=html_content,
                text_content=text_content,
                cc=cc,
                bcc=bcc,
                attachments=attachments
            )
            
        except Exception as e:
            logger.error(f"Error sending template email: {str(e)}")
            return {"success": False, "error": f"Template error: {str(e)}"}
    
    async def send_template_email_async(
        self,
        to_email: Union[str, List[str]],
        template_name: str,
        subject: str,
        context: Dict[str, Any],
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send template email asynchronously"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.send_template_email,
            to_email,
            template_name,
            subject,
            context,
            cc,
            bcc,
            attachments
        )
    
    def _check_rate_limit(self, email: str) -> bool:
        """Check if email is within rate limits"""
        try:
            key = f"email_rate_limit:{email}"
            current_count = self.redis_client.get(key)
            
            if current_count is None:
                # First email in time window
                self.redis_client.setex(key, 3600, 1)  # 1 hour window
                return True
            
            current_count = int(current_count)
            max_emails_per_hour = getattr(settings, 'MAX_EMAILS_PER_HOUR', 10)
            
            if current_count >= max_emails_per_hour:
                return False
            
            self.redis_client.incr(key)
            return True
            
        except Exception as e:
            logger.error(f"Rate limit check failed: {str(e)}")
            # Allow email if rate limit check fails
            return True
    
    def _track_delivery(self, email: str, subject: str, success: bool):
        """Track email delivery for analytics"""
        try:
            key = f"email_delivery:{email}"
            delivery_data = {
                "subject": subject,
                "success": success,
                "timestamp": asyncio.get_event_loop().time()
            }
            
            # Store delivery record for 30 days
            self.redis_client.lpush(key, str(delivery_data))
            self.redis_client.expire(key, 30 * 24 * 3600)  # 30 days
            
        except Exception as e:
            logger.error(f"Failed to track email delivery: {str(e)}")
    
    def get_delivery_stats(self, email: str) -> Dict[str, Any]:
        """Get email delivery statistics for a user"""
        try:
            key = f"email_delivery:{email}"
            records = self.redis_client.lrange(key, 0, -1)
            
            total_sent = len(records)
            successful = 0
            failed = 0
            
            for record in records:
                try:
                    data = eval(record.decode('utf-8'))
                    if data.get('success'):
                        successful += 1
                    else:
                        failed += 1
                except:
                    continue
            
            return {
                "total_sent": total_sent,
                "successful": successful,
                "failed": failed,
                "success_rate": (successful / total_sent * 100) if total_sent > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get delivery stats: {str(e)}")
            return {"error": str(e)}
    
    def test_connection(self) -> Dict[str, Any]:
        """Test SMTP connection and configuration"""
        try:
            with self._create_smtp_connection() as server:
                server.noop()  # Simple command to test connection
            
            return {"success": True, "message": "SMTP connection successful"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}

# Global email service instance
email_service = EmailService()

def send_welcome_email(email: str, name: str) -> Dict[str, Any]:
    """Send welcome email to new user"""
    return email_service.send_template_email(
        to_email=email,
        template_name="welcome",
        subject="Welcome to Banking System",
        context={"name": name, "platform_name": "Banking System"}
    )

def send_verification_email(email: str, verification_token: str, name: str) -> Dict[str, Any]:
    """Send email verification email"""
    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
    
    return email_service.send_template_email(
        to_email=email,
        template_name="email_verification",
        subject="Verify Your Email Address",
        context={
            "name": name,
            "verification_url": verification_url,
            "platform_name": "Banking System"
        }
    )

def send_password_reset_email(email: str, reset_token: str, name: str) -> Dict[str, Any]:
    """Send password reset email"""
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
    
    return email_service.send_template_email(
        to_email=email,
        template_name="password_reset",
        subject="Password Reset Request",
        context={
            "name": name,
            "reset_url": reset_url,
            "platform_name": "Banking System"
        }
    )

def send_transaction_notification(
    email: str, 
    name: str, 
    transaction_type: str, 
    amount: float, 
    account_number: str
) -> Dict[str, Any]:
    """Send transaction notification email"""
    return email_service.send_template_email(
        to_email=email,
        template_name="transaction_notification",
        subject=f"Transaction Alert - {transaction_type}",
        context={
            "name": name,
            "transaction_type": transaction_type,
            "amount": amount,
            "account_number": account_number,
            "platform_name": "Banking System"
        }
    )

def send_statement_email(
    email: str, 
    name: str, 
    statement_period: str,
    statement_attachment: bytes,
    filename: str
) -> Dict[str, Any]:
    """Send account statement via email"""
    attachments = [{
        "filename": filename,
        "content": statement_attachment,
        "content_type": "application/pdf"
    }]
    
    return email_service.send_template_email(
        to_email=email,
        template_name="statement",
        subject=f"Account Statement - {statement_period}",
        context={
            "name": name,
            "statement_period": statement_period,
            "platform_name": "Banking System"
        },
        attachments=attachments
    )