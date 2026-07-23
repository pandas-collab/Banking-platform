if not user:
                raise ValueError(f"User with ID {user_id} not found")

            # Get notification template
            template = db.query(NotificationTemplate).filter(
                NotificationTemplate.name == template_name,
                NotificationTemplate.is_active == True
            ).first()
            
            if not template:
                raise ValueError(f"Template '{template_name}' not found or inactive")

            # Create notification records for each channel
            results = {}
            
            for channel in channels:
                try:
                    notification = Notification(
                        user_id=user_id,
                        template_id=template.id,
                        channel=channel.value,
                        priority=priority.value,
                        status=NotificationStatus.PENDING.value,
                        context=context,
                        scheduled_at=scheduled_at or datetime.utcnow(),
                        expires_at=expires_at,
                        created_at=datetime.utcnow()
                    )
                    
                    db.add(notification)
                    db.flush()  # Get the ID without committing
                    
                    # Send notification based on channel
                    if scheduled_at and scheduled_at > datetime.utcnow():
                        # Schedule for later
                        await self._schedule_notification(notification, user, template, context)
                        results[channel.value] = {
                            "notification_id": notification.id,
                            "status": "scheduled",
                            "scheduled_at": scheduled_at.isoformat()
                        }
                    else:
                        # Send immediately
                        result = await self._send_immediate_notification(
                            notification, user, template, context, channel
                        )
                        results[channel.value] = result

                except Exception as channel_error:
                    logger.error(f"Failed to send notification via {channel.value}: {str(channel_error)}")
                    results[channel.value] = {
                        "status": "failed",
                        "error": str(channel_error)
                    }

            db.commit()
            return results

        except Exception as e:
            db.rollback()
            logger.error(f"Failed to send notification: {str(e)}")
            raise

    async def _send_immediate_notification(
        self,
        notification: Notification,
        user: User,
        template: NotificationTemplate,
        context: Dict[str, Any],
        channel: NotificationChannel
    ) -> Dict[str, Any]:
        """
        Send notification immediately through specified channel
        """
        try:
            if channel == NotificationChannel.EMAIL:
                return await self._send_email_notification(notification, user, template, context)
            elif channel == NotificationChannel.SMS:
                return await self._send_sms_notification(notification, user, template, context)
            elif channel == NotificationChannel.IN_APP:
                return await self._send_in_app_notification(notification, user, template, context)
            elif channel == NotificationChannel.PUSH:
                return await self._send_push_notification(notification, user, template, context)
            else:
                raise ValueError(f"Unsupported notification channel: {channel}")

        except Exception as e:
            notification.status = NotificationStatus.FAILED.value
            notification.error_message = str(e)
            notification.sent_at = datetime.utcnow()
            raise

    async def _send_email_notification(
        self,
        notification: Notification,
        user: User,
        template: NotificationTemplate,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send email notification
        """
        if not user.email:
            raise ValueError("User has no email address")

        # Render template
        subject = self._render_template(template.subject_template, context)
        body = self._render_template(template.body_template, context)

        # Send via background task for better performance
        task_result = send_email_task.delay(
            to_email=user.email,
            subject=subject,
            body=body,
            template_name=template.name,
            notification_id=notification.id
        )

        notification.status = NotificationStatus.SENT.value
        notification.sent_at = datetime.utcnow()
        notification.external_id = task_result.id

        return {
            "notification_id": notification.id,
            "status": "sent",
            "task_id": task_result.id,
            "recipient": user.email
        }

    async def _send_sms_notification(
        self,
        notification: Notification,
        user: User,
        template: NotificationTemplate,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send SMS notification
        """
        if not user.phone:
            raise ValueError("User has no phone number")

        # Render template
        message = self._render_template(template.sms_template or template.body_template, context)

        # Send via background task
        task_result = send_sms_task.delay(
            phone_number=user.phone,
            message=message,
            notification_id=notification.id
        )

        notification.status = NotificationStatus.SENT.value
        notification.sent_at = datetime.utcnow()
        notification.external_id = task_result.id

        return {
            "notification_id": notification.id,
            "status": "sent",
            "task_id": task_result.id,
            "recipient": user.phone
        }

    async def _send_in_app_notification(
        self,
        notification: Notification,
        user: User,
        template: NotificationTemplate,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send in-app notification
        """
        # Render template
        title = self._render_template(template.subject_template, context)
        message = self._render_template(template.body_template, context)

        # Store in Redis for real-time delivery
        notification_data = {
            "id": notification.id,
            "title": title,
            "message": message,
            "priority": notification.priority,
            "created_at": notification.created_at.isoformat(),
            "context": context
        }

        # Add to user's notification queue in Redis
        redis_key = f"notifications:user:{user.id}"
        await self.redis_client.lpush(redis_key, notification_data)
        await self.redis_client.expire(redis_key, 86400 * 30)  # 30 days

        # Publish to real-time channel if WebSocket is available
        await self.redis_client.publish(
            f"user_notifications:{user.id}",
            notification_data
        )

        notification.status = NotificationStatus.DELIVERED.value
        notification.sent_at = datetime.utcnow()
        notification.delivered_at = datetime.utcnow()

        return {
            "notification_id": notification.id,
            "status": "delivered",
            "recipient": f"user:{user.id}"
        }

    async def _send_push_notification(
        self,
        notification: Notification,
        user: User,
        template: NotificationTemplate,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send push notification (placeholder for future implementation)
        """
        # This would integrate with services like FCM, APNs, etc.
        # For now, we'll mark it as pending and log
        logger.info(f"Push notification queued for user {user.id}")
        
        notification.status = NotificationStatus.PENDING.value
        notification.sent_at = datetime.utcnow()

        return {
            "notification_id": notification.id,
            "status": "queued",
            "recipient": f"user:{user.id}"
        }

    async def _schedule_notification(
        self,
        notification: Notification,
        user: User,
        template: NotificationTemplate,
        context: Dict[str, Any]
    ):
        """
        Schedule notification for future delivery
        """
        # Store scheduled notification in Redis
        scheduled_data = {
            "notification_id": notification.id,
            "user_id": user.id,
            "template_id": template.id,
            "context": context,
            "channel": notification.channel
        }

        # Use Redis sorted set with timestamp as score
        timestamp = notification.scheduled_at.timestamp()
        await self.redis_client.zadd(
            "scheduled_notifications",
            {f"notification:{notification.id}": timestamp}
        )
        
        # Store notification data
        await self.redis_client.hset(
            f"notification_data:{notification.id}",
            scheduled_data
        )
        
        # Set expiration
        if notification.expires_at:
            expires_in = int((notification.expires_at - datetime.utcnow()).total_seconds())
            await self.redis_client.expire(f"notification_data:{notification.id}", expires_in)

    def _render_template(self, template: str, context: Dict[str, Any]) -> str:
        """
        Render notification template with context variables
        """
        if not template:
            return ""

        try:
            # Simple template rendering - replace {{variable}} with values
            rendered = template
            for key, value in context.items():
                placeholder = f"{{{{{key}}}}}"
                rendered = rendered.replace(placeholder, str(value))
            
            return rendered

        except Exception as e:
            logger.error(f"Template rendering error: {str(e)}")
            return template

    async def get_user_notifications(
        self,
        db: Session,
        user_id: int,
        channel: Optional[NotificationChannel] = None,
        status: Optional[NotificationStatus] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Get user's notifications with optional filtering
        """
        try:
            query = db.query(Notification).filter(Notification.user_id == user_id)
            
            if channel:
                query = query.filter(Notification.channel == channel.value)
            
            if status:
                query = query.filter(Notification.status == status.value)
            
            notifications = query.order_by(
                Notification.created_at.desc()
            ).offset(offset).limit(limit).all()

            result = []
            for notification in notifications:
                template = db.query(NotificationTemplate).filter(
                    NotificationTemplate.id == notification.template_id
                ).first()

                result.append({
                    "id": notification.id,
                    "channel": notification.channel,
                    "priority": notification.priority,
                    "status": notification.status,
                    "title": template.subject_template if template else None,
                    "message": template.body_template if template else None,
                    "context": notification.context,
                    "created_at": notification.created_at.isoformat(),
                    "sent_at": notification.sent_at.isoformat() if notification.sent_at else None,
                    "delivered_at": notification.delivered_at.isoformat() if notification.delivered_at else None
                })

            return result

        except Exception as e:
            logger.error(f"Failed to get user notifications: {str(e)}")
            raise

    async def mark_as_read(
        self,
        db: Session,
        notification_id: int,
        user_id: int
    ) -> bool:
        """
        Mark notification as read
        """
        try:
            notification = db.query(Notification).filter(
                and_(
                    Notification.id == notification_id,
                    Notification.user_id == user_id
                )
            ).first()

            if not notification:
                return False

            notification.read_at = datetime.utcnow()
            db.commit()

            return True

        except Exception as e:
            db.rollback()
            logger.error(f"Failed to mark notification as read: {str(e)}")
            raise

    async def get_notification_stats(
        self,
        db: Session,
        user_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get notification statistics
        """
        try:
            query = db.query(Notification)
            
            if user_id:
                query = query.filter(Notification.user_id == user_id)
            
            if start_date:
                query = query.filter(Notification.created_at >= start_date)
            
            if end_date:
                query = query.filter(Notification.created_at <= end_date)

            total = query.count()
            sent = query.filter(Notification.status == NotificationStatus.SENT.value).count()
            delivered = query.filter(Notification.status == NotificationStatus.DELIVERED.value).count()
            failed = query.filter(Notification.status == NotificationStatus.FAILED.value).count()

            # Channel breakdown
            email_count = query.filter(Notification.channel == NotificationChannel.EMAIL.value).count()
            sms_count = query.filter(Notification.channel == NotificationChannel.SMS.value).count()
            in_app_count = query.filter(Notification.channel == NotificationChannel.IN_APP.value).count()

            return {
                "total_notifications": total,
                "sent": sent,
                "delivered": delivered,
                "failed": failed,
                "success_rate": (delivered / total * 100) if total > 0 else 0,
                "channel_breakdown": {
                    "email": email_count,
                    "sms": sms_count,
                    "in_app": in_app_count
                }
            }

        except Exception as e:
            logger.error(f"Failed to get notification stats: {str(e)}")
            raise

    async def cleanup_expired_notifications(self, db: Session) -> int:
        """
        Clean up expired notifications
        """
        try:
            now = datetime.utcnow()
            expired_notifications = db.query(Notification).filter(
                and_(
                    Notification.expires_at.isnot(None),
                    Notification.expires_at < now,
                    Notification.status.in_([
                        NotificationStatus.PENDING.value,
                        NotificationStatus.SENT.value
                    ])
                )
            )

            count = expired_notifications.count()
            expired_notifications.update({
                "status": NotificationStatus.CANCELLED.value,
                "error_message": "Notification expired"
            })

            db.commit()
            logger.info(f"Cleaned up {count} expired notifications")
            
            return count

        except Exception as e:
            db.rollback()
            logger.error(f"Failed to cleanup expired notifications: {str(e)}")
            raise


# Global notification service instance
notification_service = NotificationService()