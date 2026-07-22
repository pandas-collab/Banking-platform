ip_address=None, severity='high', **kwargs):
        """Helper method to create security-related audit events"""
        return cls(
            event_type=event_type,
            action='SECURITY_EVENT',
            description=description,
            user_id=user_id,
            ip_address=ip_address,
            severity=severity,
            category='security',
            **kwargs
        )
    
    @classmethod
    def create_financial_event(cls, event_type: str, action: str, description: str,
                              user_id=None, customer_id=None, resource_type=None,
                              resource_id=None, old_values=None, new_values=None, **kwargs):
        """Helper method to create financial transaction audit events"""
        return cls(
            event_type=event_type,
            action=action,
            description=description,
            user_id=user_id,
            customer_id=customer_id,
            resource_type=resource_type,
            resource_id=resource_id,
            old_values=old_values,
            new_values=new_values,
            severity='medium',
            category='financial',
            retention_period_days=2555,  # 7 years for financial records
            **kwargs
        )
    
    @classmethod
    def create_admin_event(cls, event_type: str, action: str, description: str,
                          user_id=None, resource_type=None, resource_id=None,
                          old_values=None, new_values=None, **kwargs):
        """Helper method to create administrative action audit events"""
        return cls(
            event_type=event_type,
            action=action,
            description=description,
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
            old_values=old_values,
            new_values=new_values,
            severity='high',
            category='administrative',
            **kwargs
        )