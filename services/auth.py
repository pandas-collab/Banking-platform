if not validate_email(user_data.email):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid email format"
                )
            
            # Validate phone format
            if not validate_phone(user_data.phone):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid phone number format"
                )
            
            # Check if user already exists
            existing_user = user_crud.get_by_email(self.db, email=user_data.email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User with this email already exists"
                )
            
            existing_phone = user_crud.get_by_phone(self.db, phone=user_data.phone)
            if existing_phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User with this phone number already exists"
                )
            
            # Create user
            user_create_data = {
                "email": user_data.email,
                "hashed_password": get_password_hash(user_data.password),
                "full_name": user_data.full_name,
                "phone": user_data.phone,
                "is_active": False,
                "is_verified": False,
                "email_verification_token": str(uuid4()),
                "phone_verification_code": self._generate_verification_code()
            }
            
            user = user_crud.create(self.db, obj_in=user_create_data)
            
            # Create customer profile
            customer_data = {
                "user_id": user.id,
                "date_of_birth": user_data.date_of_birth,
                "address": user_data.address,
                "city": user_data.city,
                "state": user_data.state,
                "postal_code": user_data.postal_code,
                "country": user_data.country,
                "kyc_status": "pending"
            }
            
            customer = customer_crud.create(self.db, obj_in=customer_data)
            
            # Send verification email
            await send_verification_email(
                email=user.email,
                verification_token=user.email_verification_token,
                user_name=user.full_name
            )
            
            # Send SMS verification
            await send_sms_verification(
                phone=user.phone,
                verification_code=user.phone_verification_code
            )
            
            logger.info(f"User registered successfully: {user.email}")
            
            return {
                "user_id": user.id,
                "email": user.email,
                "message": "Registration successful. Please verify your email and phone number."
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Registration failed"
            )
    
    async def login_user(self, login_data: UserLogin) -> Dict[str, Any]:
        """
        Authenticate user and return tokens.
        
        Args:
            login_data: User login credentials
            
        Returns:
            Dict containing access token, refresh token, and user info
            
        Raises:
            HTTPException: If authentication fails
        """
        try:
            # Get user by email
            user = user_crud.get_by_email(self.db, email=login_data.email)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            # Verify password
            if not verify_password(login_data.password, user.hashed_password):
                # Log failed login attempt
                user_crud.log_failed_login(self.db, user_id=user.id)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            # Check if user is active
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Account is disabled"
                )
            
            # Check if user is verified
            if not user.is_verified:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Please verify your email and phone number first"
                )
            
            # Generate tokens
            access_token = create_access_token(
                data={"sub": str(user.id), "email": user.email}
            )
            refresh_token = create_refresh_token(
                data={"sub": str(user.id), "email": user.email}
            )
            
            # Update last login
            user_crud.update_last_login(self.db, user_id=user.id)
            
            logger.info(f"User logged in successfully: {user.email}")
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "full_name": user.full_name,
                    "role": user.role
                }
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Login failed"
            )
    
    async def verify_email(self, token: str) -> Dict[str, str]:
        """
        Verify user email using verification token.
        
        Args:
            token: Email verification token
            
        Returns:
            Dict with verification status message
            
        Raises:
            HTTPException: If verification fails
        """
        try:
            user = user_crud.get_by_verification_token(self.db, token=token)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid verification token"
                )
            
            # Update user verification status
            update_data = {
                "is_verified": True,
                "email_verified_at": datetime.utcnow(),
                "email_verification_token": None
            }
            
            user_crud.update(self.db, db_obj=user, obj_in=update_data)
            
            # Activate user if both email and phone are verified
            if user.phone_verified_at:
                user_crud.update(self.db, db_obj=user, obj_in={"is_active": True})
            
            logger.info(f"Email verified for user: {user.email}")
            
            return {"message": "Email verified successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Email verification error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Email verification failed"
            )
    
    async def verify_phone(self, user_id: int, code: str) -> Dict[str, str]:
        """
        Verify user phone using verification code.
        
        Args:
            user_id: User ID
            code: SMS verification code
            
        Returns:
            Dict with verification status message
            
        Raises:
            HTTPException: If verification fails
        """
        try:
            user = user_crud.get(self.db, id=user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            if user.phone_verification_code != code:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid verification code"
                )
            
            # Check if code is expired (valid for 10 minutes)
            if user.phone_verification_sent_at:
                expiry_time = user.phone_verification_sent_at + timedelta(minutes=10)
                if datetime.utcnow() > expiry_time:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Verification code expired"
                    )
            
            # Update user verification status
            update_data = {
                "phone_verified_at": datetime.utcnow(),
                "phone_verification_code": None,
                "phone_verification_sent_at": None
            }
            
            user_crud.update(self.db, db_obj=user, obj_in=update_data)
            
            # Activate user if both email and phone are verified
            if user.email_verified_at:
                user_crud.update(self.db, db_obj=user, obj_in={"is_active": True})
            
            logger.info(f"Phone verified for user: {user.email}")
            
            return {"message": "Phone verified successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Phone verification error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Phone verification failed"
            )
    
    async def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Generate new access token using refresh token.
        
        Args:
            refresh_token: JWT refresh token
            
        Returns:
            Dict containing new access token
            
        Raises:
            HTTPException: If token refresh fails
        """
        try:
            # Decode refresh token
            payload = jwt.decode(
                refresh_token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            
            user_id = payload.get("sub")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token"
                )
            
            # Get user
            user = user_crud.get(self.db, id=int(user_id))
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found"
                )
            
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User is inactive"
                )
            
            # Generate new access token
            access_token = create_access_token(
                data={"sub": str(user.id), "email": user.email}
            )
            
            return {
                "access_token": access_token,
                "token_type": "bearer"
            }
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        except Exception as e:
            logger.error(f"Token refresh error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Token refresh failed"
            )
    
    async def forgot_password(self, email: str) -> Dict[str, str]:
        """
        Initiate password reset process.
        
        Args:
            email: User email address
            
        Returns:
            Dict with status message
            
        Raises:
            HTTPException: If process fails
        """
        try:
            user = user_crud.get_by_email(self.db, email=email)
            if not user:
                # Don't reveal if email exists or not
                return {"message": "If the email exists, a reset link has been sent"}
            
            # Generate password reset token
            reset_token = str(uuid4())
            reset_expires = datetime.utcnow() + timedelta(hours=1)
            
            update_data = {
                "password_reset_token": reset_token,
                "password_reset_expires": reset_expires
            }
            
            user_crud.update(self.db, db_obj=user, obj_in=update_data)
            
            # Send password reset email
            await send_password_reset_email(
                email=user.email,
                reset_token=reset_token,
                user_name=user.full_name
            )
            
            logger.info(f"Password reset initiated for user: {user.email}")
            
            return {"message": "If the email exists, a reset link has been sent"}
            
        except Exception as e:
            logger.error(f"Forgot password error: {str(e)}")
            return {"message": "If the email exists, a reset link has been sent"}
    
    async def reset_password(self, token: str, new_password: str) -> Dict[str, str]:
        """
        Reset user password using reset token.
        
        Args:
            token: Password reset token
            new_password: New password
            
        Returns:
            Dict with status message
            
        Raises:
            HTTPException: If reset fails
        """
        try:
            user = user_crud.get_by_reset_token(self.db, token=token)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid or expired reset token"
                )
            
            # Check if token is expired
            if user.password_reset_expires < datetime.utcnow():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Reset token has expired"
                )
            
            # Update password
            update_data = {
                "hashed_password": get_password_hash(new_password),
                "password_reset_token": None,
                "password_reset_expires": None,
                "password_changed_at": datetime.utcnow()
            }
            
            user_crud.update(self.db, db_obj=user, obj_in=update_data)
            
            logger.info(f"Password reset successful for user: {user.email}")
            
            return {"message": "Password reset successful"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Password reset error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Password reset failed"
            )
    
    async def change_password(self, user_id: int, current_password: str, new_password: str) -> Dict[str, str]:
        """
        Change user password.
        
        Args:
            user_id: User ID
            current_password: Current password
            new_password: New password
            
        Returns:
            Dict with status message
            
        Raises:
            HTTPException: If password change fails
        """
        try:
            user = user_crud.get(self.db, id=user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Verify current password
            if not verify_password(current_password, user.hashed_password):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Current password is incorrect"
                )
            
            # Update password
            update_data = {
                "hashed_password": get_password_hash(new_password),
                "password_changed_at": datetime.utcnow()
            }
            
            user_crud.update(self.db, db_obj=user, obj_in=update_data)
            
            logger.info(f"Password changed for user: {user.email}")
            
            return {"message": "Password changed successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Password change error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Password change failed"
            )
    
    def _generate_verification_code(self) -> str:
        """Generate a 6-digit verification code."""
        import random
        return f"{random.randint(100000, 999999)}"
    
    async def logout_user(self, user_id: int, token: str) -> Dict[str, str]:
        """
        Logout user and invalidate token.
        
        Args:
            user_id: User ID
            token: Access token to invalidate
            
        Returns:
            Dict with status message
        """
        try:
            # In a production system, you might want to maintain a blacklist
            # of invalidated tokens in Redis or database
            # For now, we'll just log the logout
            
            user = user_crud.get(self.db, id=user_id)
            if user:
                logger.info(f"User logged out: {user.email}")
            
            return {"message": "Logged out successfully"}
            
        except Exception as e:
            logger.error(f"Logout error: {str(e)}")
            return {"message": "Logged out successfully"}


def get_auth_service(db: Session = None) -> AuthService:
    """Get authentication service instance."""
    if db is None:
        db = next(get_db())
    return AuthService(db)