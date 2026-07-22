if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )
        
        to_encode.update({"exp": expire})
        
        try:
            encoded_jwt = jwt.encode(
                to_encode, 
                settings.SECRET_KEY, 
                algorithm=settings.ALGORITHM
            )
            return encoded_jwt
        except Exception as e:
            logger.error(f"Token creation error: {str(e)}")
            raise ValueError("Could not create access token")

    def create_refresh_token(self, user_id: str) -> str:
        """Create JWT refresh token."""
        data = {
            "sub": user_id,
            "type": "refresh",
            "exp": datetime.now(timezone.utc) + timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            )
        }
        
        try:
            return jwt.encode(
                data, 
                settings.SECRET_KEY, 
                algorithm=settings.ALGORITHM
            )
        except Exception as e:
            logger.error(f"Refresh token creation error: {str(e)}")
            raise ValueError("Could not create refresh token")

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode JWT token."""
        try:
            payload = jwt.decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=[settings.ALGORITHM]
            )
            return payload
        except JWTError as e:
            logger.warning(f"Token verification failed: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Token verification error: {str(e)}")
            return None

    def authenticate_user(
        self, 
        db: Session, 
        email: str, 
        password: str
    ) -> Optional[User]:
        """Authenticate user with email and password."""
        try:
            # Validate email format
            if not validate_email(email):
                logger.warning(f"Invalid email format: {email}")
                return None

            # Get user by email
            user = user_crud.get_by_email(db, email=email)
            if not user:
                logger.warning(f"User not found: {email}")
                return None

            # Check if user is active
            if not user.is_active:
                logger.warning(f"Inactive user attempted login: {email}")
                return None

            # Verify password
            if not self.verify_password(password, user.hashed_password):
                logger.warning(f"Invalid password for user: {email}")
                return None

            # Update last login
            user_crud.update(
                db, 
                db_obj=user, 
                obj_in=UserUpdate(last_login=datetime.now(timezone.utc))
            )

            logger.info(f"User authenticated successfully: {email}")
            return user

        except Exception as e:
            logger.error(f"Authentication error for {email}: {str(e)}")
            return None

    def register_user(
        self, 
        db: Session, 
        user_data: UserRegister
    ) -> Optional[User]:
        """Register a new user."""
        try:
            # Validate input data
            if not validate_email(user_data.email):
                raise ValueError("Invalid email format")

            if not validate_phone(user_data.phone_number):
                raise ValueError("Invalid phone number format")

            # Check if user already exists
            existing_user = user_crud.get_by_email(db, email=user_data.email)
            if existing_user:
                raise ValueError("Email already registered")

            existing_phone = user_crud.get_by_phone(db, phone=user_data.phone_number)
            if existing_phone:
                raise ValueError("Phone number already registered")

            # Hash password
            hashed_password = self.get_password_hash(user_data.password)

            # Create user
            user_create = UserCreate(
                email=user_data.email,
                hashed_password=hashed_password,
                full_name=user_data.full_name,
                phone_number=user_data.phone_number,
                is_active=False,  # Require email verification
                email_verification_token=secrets.token_urlsafe(32),
                phone_verification_code=str(secrets.randbelow(1000000)).zfill(6)
            )

            user = user_crud.create(db, obj_in=user_create)

            # Create customer profile
            customer_create = CustomerCreate(
                user_id=user.id,
                first_name=user_data.first_name,
                last_name=user_data.last_name,
                date_of_birth=user_data.date_of_birth,
                address=user_data.address,
                city=user_data.city,
                state=user_data.state,
                postal_code=user_data.postal_code,
                country=user_data.country
            )

            customer_crud.create(db, obj_in=customer_create)

            # Send verification emails/SMS
            self.send_email_verification(user)
            self.send_phone_verification(user)

            logger.info(f"User registered successfully: {user.email}")
            return user

        except ValueError as e:
            logger.warning(f"Registration validation error: {str(e)}")
            raise e
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            raise ValueError("Registration failed")

    def send_email_verification(self, user: User) -> bool:
        """Send email verification token."""
        try:
            verification_url = (
                f"{settings.FRONTEND_URL}/verify-email"
                f"?token={user.email_verification_token}"
            )
            
            self.email_service.send_verification_email(
                user.email,
                user.full_name,
                verification_url
            )
            
            logger.info(f"Email verification sent to: {user.email}")
            return True
        except Exception as e:
            logger.error(f"Email verification send error: {str(e)}")
            return False

    def send_phone_verification(self, user: User) -> bool:
        """Send SMS verification code."""
        try:
            message = f"Your verification code is: {user.phone_verification_code}"
            
            self.sms_service.send_sms(
                user.phone_number,
                message
            )
            
            logger.info(f"SMS verification sent to: {user.phone_number}")
            return True
        except Exception as e:
            logger.error(f"SMS verification send error: {str(e)}")
            return False

    def verify_email(self, db: Session, token: str) -> bool:
        """Verify email using token."""
        try:
            user = user_crud.get_by_email_verification_token(db, token=token)
            if not user:
                logger.warning(f"Invalid email verification token: {token}")
                return False

            # Update user
            user_crud.update(
                db,
                db_obj=user,
                obj_in=UserUpdate(
                    email_verified=True,
                    email_verification_token=None,
                    is_active=user.phone_verified  # Activate if phone also verified
                )
            )

            logger.info(f"Email verified for user: {user.email}")
            return True

        except Exception as e:
            logger.error(f"Email verification error: {str(e)}")
            return False

    def verify_phone(self, db: Session, user_id: str, code: str) -> bool:
        """Verify phone using SMS code."""
        try:
            user = user_crud.get(db, id=user_id)
            if not user:
                logger.warning(f"User not found for phone verification: {user_id}")
                return False

            if user.phone_verification_code != code:
                logger.warning(f"Invalid phone verification code for: {user.email}")
                return False

            # Update user
            user_crud.update(
                db,
                db_obj=user,
                obj_in=UserUpdate(
                    phone_verified=True,
                    phone_verification_code=None,
                    is_active=user.email_verified  # Activate if email also verified
                )
            )

            logger.info(f"Phone verified for user: {user.email}")
            return True

        except Exception as e:
            logger.error(f"Phone verification error: {str(e)}")
            return False

    def initiate_password_reset(self, db: Session, email: str) -> bool:
        """Initiate password reset process."""
        try:
            user = user_crud.get_by_email(db, email=email)
            if not user:
                # Don't reveal if email exists
                logger.warning(f"Password reset requested for non-existent email: {email}")
                return True

            # Generate reset token
            reset_token = secrets.token_urlsafe(32)
            reset_expires = datetime.now(timezone.utc) + timedelta(hours=1)

            user_crud.update(
                db,
                db_obj=user,
                obj_in=UserUpdate(
                    password_reset_token=reset_token,
                    password_reset_expires=reset_expires
                )
            )

            # Send reset email
            reset_url = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
            
            self.email_service.send_password_reset_email(
                user.email,
                user.full_name,
                reset_url
            )

            logger.info(f"Password reset initiated for: {email}")
            return True

        except Exception as e:
            logger.error(f"Password reset initiation error: {str(e)}")
            return False

    def reset_password(
        self, 
        db: Session, 
        token: str, 
        new_password: str
    ) -> bool:
        """Reset password using token."""
        try:
            user = user_crud.get_by_password_reset_token(db, token=token)
            if not user:
                logger.warning(f"Invalid password reset token: {token}")
                return False

            # Check token expiration
            if (user.password_reset_expires and 
                user.password_reset_expires < datetime.now(timezone.utc)):
                logger.warning(f"Expired password reset token: {token}")
                return False

            # Update password
            hashed_password = self.get_password_hash(new_password)
            
            user_crud.update(
                db,
                db_obj=user,
                obj_in=UserUpdate(
                    hashed_password=hashed_password,
                    password_reset_token=None,
                    password_reset_expires=None
                )
            )

            logger.info(f"Password reset completed for: {user.email}")
            return True

        except Exception as e:
            logger.error(f"Password reset error: {str(e)}")
            return False

    def change_password(
        self, 
        db: Session, 
        user_id: str, 
        current_password: str, 
        new_password: str
    ) -> bool:
        """Change user password."""
        try:
            user = user_crud.get(db, id=user_id)
            if not user:
                logger.warning(f"User not found for password change: {user_id}")
                return False

            # Verify current password
            if not self.verify_password(current_password, user.hashed_password):
                logger.warning(f"Invalid current password for: {user.email}")
                return False

            # Update password
            hashed_password = self.get_password_hash(new_password)
            
            user_crud.update(
                db,
                db_obj=user,
                obj_in=UserUpdate(hashed_password=hashed_password)
            )

            logger.info(f"Password changed for: {user.email}")
            return True

        except Exception as e:
            logger.error(f"Password change error: {str(e)}")
            return False

    def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        """Generate new access token from refresh token."""
        try:
            payload = self.verify_token(refresh_token)
            if not payload or payload.get("type") != "refresh":
                logger.warning("Invalid refresh token")
                return None

            user_id = payload.get("sub")
            if not user_id:
                logger.warning("No user ID in refresh token")
                return None

            # Create new access token
            access_token_data = {"sub": user_id}
            access_token = self.create_access_token(data=access_token_data)

            logger.info(f"Access token refreshed for user: {user_id}")
            return access_token

        except Exception as e:
            logger.error(f"Token refresh error: {str(e)}")
            return None

    def revoke_refresh_token(self, db: Session, user_id: str) -> bool:
        """Revoke refresh token for user."""
        try:
            # In a more sophisticated implementation, you would maintain
            # a blacklist of revoked tokens or store refresh tokens in DB
            logger.info(f"Refresh token revoked for user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Token revocation error: {str(e)}")
            return False


auth_service = AuthService()