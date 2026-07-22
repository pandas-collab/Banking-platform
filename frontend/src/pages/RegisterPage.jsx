import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import RegisterForm from '../components/auth/RegisterForm';

const RegisterPage = () => {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [registrationError, setRegistrationError] = useState('');

  const handleRegister = async (formData) => {
    setIsLoading(true);
    setRegistrationError('');

    try {
      // Simulate API call delay
      await new Promise(resolve => setTimeout(resolve, 2000));

      // In real app, would call registration API
      console.log('Registration data:', formData);

      // Store temporary registration data for email verification
      sessionStorage.setItem('pendingRegistration', JSON.stringify({
        email: formData.email,
        firstName: formData.firstName,
        lastName: formData.lastName,
        registrationTime: new Date().toISOString()
      }));

      // Navigate to email verification
      navigate('/verify-email');
    } catch (error) {
      setRegistrationError('Registration failed. Please try again later.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="register-page">
      <div className="register-container">
        <div className="register-header">
          <h1>Create Your Account</h1>
          <p>Join SecureBank for secure and convenient banking</p>
        </div>

        {registrationError && (
          <div className="alert alert-error">
            {registrationError}
          </div>
        )}

        <RegisterForm onSubmit={handleRegister} isLoading={isLoading} />

        <div className="login-link">
          <p>
            Already have an account?{' '}
            <Link to="/login" className="back-to-login-link">
              Back to Login
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
