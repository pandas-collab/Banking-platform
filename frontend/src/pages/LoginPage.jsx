import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import LoginForm from '../components/auth/LoginForm';
import ForgotPasswordForm from '../components/auth/ForgotPasswordForm';
import { mockUsers } from '../utils/mockData';

const LoginPage = () => {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [showForgotPassword, setShowForgotPassword] = useState(false);
  const [loginError, setLoginError] = useState('');

  const handleLogin = async (formData) => {
    setIsLoading(true);
    setLoginError('');

    try {
      // Simulate API call delay
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Find user in mock data
      const user = mockUsers.find(u =>
        u.email === formData.email && u.password === formData.password
      );

      if (user) {
        // Store user session (in real app, this would be JWT)
        localStorage.setItem('user', JSON.stringify({
          id: user.id,
          email: user.email,
          firstName: user.firstName,
          lastName: user.lastName,
          role: user.role,
          isVerified: user.isVerified
        }));

        if (formData.rememberMe) {
          localStorage.setItem('rememberMe', 'true');
        }

        // Role-based redirect to dashboard
        navigate('/dashboard');
      } else {
        setLoginError('Invalid email or password. Please try again.');
      }
    } catch (error) {
      setLoginError('Login failed. Please try again later.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleForgotPassword = async (email) => {
    setIsLoading(true);
    try {
      // Simulate sending reset email
      await new Promise(resolve => setTimeout(resolve, 1500));
      // In real app, would call API to send reset email
      console.log('Password reset email sent to:', email);
    } catch (error) {
      console.error('Failed to send reset email:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-header">
          <h1>Welcome Back</h1>
          <p>Sign in to your SecureBank account</p>
        </div>

        {loginError && (
          <div className="alert alert-error">
            {loginError}
          </div>
        )}

        <LoginForm onSubmit={handleLogin} isLoading={isLoading} />

        <div className="login-links">
          <button
            type="button"
            className="link-button"
            onClick={() => setShowForgotPassword(true)}
          >
            Forgot Password?
          </button>
        </div>

        <div className="register-link">
          <p>
            Don't have an account?{' '}
            <Link to="/register" className="create-account-link">
              Create Account
            </Link>
          </p>
        </div>
      </div>

      <ForgotPasswordForm
        isOpen={showForgotPassword}
        onClose={() => setShowForgotPassword(false)}
        onSubmit={handleForgotPassword}
        isLoading={isLoading}
      />
    </div>
  );
};

export default LoginPage;
