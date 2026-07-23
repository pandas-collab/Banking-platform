id="welcome",
                name="Welcome Message",
                content="Welcome to {bank_name}! Your account has been created successfully. Account Number: {account_number}",
                variables=["bank_name", "account_number"]
            ),
            "otp": SMSTemplate(
                id="otp",
                name="OTP Verification",
                content="Your {bank_name} verification code is: {otp}. Valid for {validity} minutes. Do not share this code.",
                variables=["bank_name", "otp", "validity"]
            ),
            "transaction_alert": SMSTemplate(
                id="transaction_alert",
                name="Transaction Alert",
                content="Transaction Alert: {transaction_type} of {currency}{amount} on {date}. Balance: {currency}{balance}. Ref: {reference}",
                variables=["transaction_type", "amount", "date", "balance", "reference", "currency"]
            ),
            "low_balance": SMSTemplate(
                id="low_balance",
                name="Low Balance Alert",
                content="Low Balance Alert: Your account balance is {currency}{balance}. Please top up your account.",
                variables=["balance", "currency"]
            ),
            "loan_approval": SMSTemplate(
                id="loan_approval",
                name="Loan Approval",
                content="Congratulations! Your loan of {currency}{amount} has been approved. Loan ID: {loan_id}. Terms apply.",
                variables=["amount", "loan_id", "currency"]
            ),
            "payment_reminder": SMSTemplate(
                id="payment_reminder",
                name="Payment Reminder",
                content="Payment Reminder: Your {payment_type} of {currency}{amount} is due on {due_date}. Ref: {reference}",
                variables=["payment_type", "amount", "due_date", "reference", "currency"]
            ),
            "security_alert": SMSTemplate(
                id="security_alert",
                name="Security Alert",
                content="Security Alert: {alert_message} at {timestamp}. If this wasn't you, contact us immediately.",
                variables=["alert_message", "timestamp"]
            )
        }
        return templates

    def _validate_phone_number(self, phone: str) -> bool:
        """Validate phone number format"""
        import re
        # Remove all non-digit characters
        clean_phone = re.sub(r'\D', '', phone)
        
        # Check if it's a valid length (10-15 digits)
        if len(clean_phone) < 10 or len(clean_phone) > 15:
            return False
            
        # Should start with country code or local format
        return True

    def _format_phone_number(self, phone: str) -> str:
        """Format phone number for SMS API"""
        import re
        # Remove all non-digit characters
        clean_phone = re.sub(r'\D', '', phone)
        
        # Add default country code if not present
        if not clean_phone.startswith(settings.DEFAULT_COUNTRY_CODE):
            if len(clean_phone) == 10:  # Local number
                clean_phone = settings.DEFAULT_COUNTRY_CODE + clean_phone
                
        return clean_phone

    def _render_template(self, template_id: str, variables: Dict[str, Any]) -> str:
        """Render SMS template with variables"""
        try:
            template = self.templates.get(template_id)
            if not template:
                raise ValueError(f"Template {template_id} not found")
            
            if not template.active:
                raise ValueError(f"Template {template_id} is inactive")
            
            # Check if all required variables are provided
            missing_vars = set(template.variables) - set(variables.keys())
            if missing_vars:
                raise ValueError(f"Missing template variables: {missing_vars}")
            
            # Render template
            message = template.content.format(**variables)
            return message
            
        except Exception as e:
            logger.error(f"Template rendering failed: {str(e)}")
            raise

    async def send_sms(self, request: SMSRequest) -> SMSResponse:
        """Send SMS message"""
        try:
            # Validate phone number
            if not self._validate_phone_number(request.to):
                return SMSResponse(
                    success=False,
                    error="Invalid phone number format",
                    status="failed"
                )
            
            # Format phone number
            formatted_phone = self._format_phone_number(request.to)
            
            # Prepare message
            if request.template_id and request.template_variables:
                message = self._render_template(request.template_id, request.template_variables)
            else:
                message = request.message
            
            # Check message length
            if len(message) > settings.SMS_MAX_LENGTH:
                return SMSResponse(
                    success=False,
                    error=f"Message too long. Maximum {settings.SMS_MAX_LENGTH} characters allowed",
                    status="failed"
                )
            
            # Check rate limiting
            if not await self._check_rate_limit(formatted_phone):
                return SMSResponse(
                    success=False,
                    error="Rate limit exceeded",
                    status="failed"
                )
            
            # Send SMS via API
            response = await self._send_via_api(formatted_phone, message)
            
            # Store delivery tracking
            if response.success and response.message_id:
                await self._store_delivery_status(
                    response.message_id,
                    formatted_phone,
                    message,
                    "sent"
                )
            
            return response
            
        except Exception as e:
            logger.error(f"SMS sending failed: {str(e)}")
            return SMSResponse(
                success=False,
                error=str(e),
                status="failed"
            )

    async def _send_via_api(self, phone: str, message: str) -> SMSResponse:
        """Send SMS via external API"""
        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "to": phone,
                    "from": self.sender_id,
                    "text": message,
                    "api_key": self.api_key
                }
                
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                }
                
                response = await client.post(
                    self.api_url,
                    json=payload,
                    headers=headers,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return SMSResponse(
                        success=True,
                        message_id=result.get("message_id"),
                        status="sent"
                    )
                else:
                    error_msg = f"API error: {response.status_code}"
                    try:
                        error_data = response.json()
                        error_msg = error_data.get("error", error_msg)
                    except:
                        pass
                    
                    return SMSResponse(
                        success=False,
                        error=error_msg,
                        status="failed"
                    )
                    
        except httpx.TimeoutException:
            return SMSResponse(
                success=False,
                error="SMS API timeout",
                status="failed"
            )
        except Exception as e:
            return SMSResponse(
                success=False,
                error=f"SMS API error: {str(e)}",
                status="failed"
            )

    async def _check_rate_limit(self, phone: str) -> bool:
        """Check SMS rate limiting"""
        try:
            key = f"sms_rate_limit:{phone}"
            current_count = await self.redis_client.get(key)
            
            if current_count is None:
                # First SMS for this phone
                await self.redis_client.setex(
                    key,
                    timedelta(hours=1),
                    1
                )
                return True
            
            if int(current_count) >= settings.SMS_RATE_LIMIT_PER_HOUR:
                return False
            
            # Increment counter
            await self.redis_client.incr(key)
            return True
            
        except Exception as e:
            logger.error(f"Rate limit check failed: {str(e)}")
            return True  # Allow on error to not block legitimate messages

    async def _store_delivery_status(self, message_id: str, phone: str, message: str, status: str):
        """Store SMS delivery status for tracking"""
        try:
            delivery_data = {
                "message_id": message_id,
                "phone": phone,
                "message": message,
                "status": status,
                "sent_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            
            key = f"sms_delivery:{message_id}"
            await self.redis_client.setex(
                key,
                timedelta(days=7),  # Keep for 7 days
                json.dumps(delivery_data)
            )
            
        except Exception as e:
            logger.error(f"Failed to store delivery status: {str(e)}")

    async def get_delivery_status(self, message_id: str) -> Optional[SMSDeliveryStatus]:
        """Get SMS delivery status"""
        try:
            key = f"sms_delivery:{message_id}"
            data = await self.redis_client.get(key)
            
            if not data:
                return None
            
            delivery_data = json.loads(data)
            return SMSDeliveryStatus(
                message_id=delivery_data["message_id"],
                status=delivery_data["status"],
                delivered_at=datetime.fromisoformat(delivery_data.get("delivered_at")) if delivery_data.get("delivered_at") else None,
                error_message=delivery_data.get("error_message")
            )
            
        except Exception as e:
            logger.error(f"Failed to get delivery status: {str(e)}")
            return None

    async def update_delivery_status(self, message_id: str, status: str, error_message: Optional[str] = None):
        """Update SMS delivery status (webhook callback)"""
        try:
            key = f"sms_delivery:{message_id}"
            data = await self.redis_client.get(key)
            
            if not data:
                logger.warning(f"No delivery record found for message_id: {message_id}")
                return
            
            delivery_data = json.loads(data)
            delivery_data["status"] = status
            delivery_data["updated_at"] = datetime.utcnow().isoformat()
            
            if status == "delivered":
                delivery_data["delivered_at"] = datetime.utcnow().isoformat()
            
            if error_message:
                delivery_data["error_message"] = error_message
            
            await self.redis_client.setex(
                key,
                timedelta(days=7),
                json.dumps(delivery_data)
            )
            
        except Exception as e:
            logger.error(f"Failed to update delivery status: {str(e)}")

    async def send_otp(self, phone: str, otp: str, validity_minutes: int = 5) -> SMSResponse:
        """Send OTP SMS"""
        return await self.send_sms(SMSRequest(
            to=phone,
            message="",
            template_id="otp",
            template_variables={
                "bank_name": settings.BANK_NAME,
                "otp": otp,
                "validity": str(validity_minutes)
            }
        ))

    async def send_transaction_alert(self, phone: str, transaction_data: Dict[str, Any]) -> SMSResponse:
        """Send transaction alert SMS"""
        return await self.send_sms(SMSRequest(
            to=phone,
            message="",
            template_id="transaction_alert",
            template_variables=transaction_data
        ))

    async def send_welcome_message(self, phone: str, account_number: str) -> SMSResponse:
        """Send welcome message SMS"""
        return await self.send_sms(SMSRequest(
            to=phone,
            message="",
            template_id="welcome",
            template_variables={
                "bank_name": settings.BANK_NAME,
                "account_number": account_number
            }
        ))

    async def send_bulk_sms(self, requests: List[SMSRequest]) -> List[SMSResponse]:
        """Send bulk SMS messages"""
        results = []
        
        for request in requests:
            try:
                result = await self.send_sms(request)
                results.append(result)
            except Exception as e:
                logger.error(f"Bulk SMS failed for {request.to}: {str(e)}")
                results.append(SMSResponse(
                    success=False,
                    error=str(e),
                    status="failed"
                ))
        
        return results

    def get_template(self, template_id: str) -> Optional[SMSTemplate]:
        """Get SMS template by ID"""
        return self.templates.get(template_id)

    def list_templates(self) -> List[SMSTemplate]:
        """List all SMS templates"""
        return list(self.templates.values())

    def add_template(self, template: SMSTemplate) -> bool:
        """Add new SMS template"""
        try:
            self.templates[template.id] = template
            return True
        except Exception as e:
            logger.error(f"Failed to add template: {str(e)}")
            return False

# Global SMS service instance
sms_service = SMSService()