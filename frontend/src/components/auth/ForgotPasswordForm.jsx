import React, { useState } from 'react';

const ForgotPasswordForm = ({ isOpen, onClose, onSubmit, isLoading = false }) => {
  const [email, setEmail] = useState('');
  const [errors, setErrors] = useState({});
  const [isSubmitted, setIsSubmitted] = useState(false);

  const validateEmail = () => {
    const newErrors = {};

    if (!email) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      newErrors.email = 'Please enter a valid email address';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (validateEmail()) {
      onSubmit(email);
      setIsSubmitted(true);
    }
  };

  const handleClose = () => {
    setEmail('');
    setErrors({});
    setIsSubmitted(false);
    onClose();
  };

  const handleEmailChange = (e) => {
    setEmail(e.target.value);
    if (errors.email) {
      setErrors(prev => ({ ...prev, email: '' }));
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay">
      <div className="modal-content forgot-password-modal">
        <div className="modal-header">
          <h2>Forgot Password</h2>
          <button
            type="button"
            className="modal-close"
            onClick={handleClose}
            aria-label="Close modal"
          >

          </button>
        </div>

        <div className="modal-body">
          {!isSubmitted ? (
            <form onSubmit={handleSubmit}>
              <p className="modal-description">
                Enter your email address and we'll send you a link to reset your password.
              </p>

              <div className="form-group">
                <label htmlFor="reset-email">Email Address</label>
                <input
                  type="email"
                  id="reset-email"
                  name="email"
                  value={email}
                  onChange={handleEmailChange}
                  className={`form-input ${errors.email ? 'error' : ''}`}
                  placeholder="Enter your registered email"
                  autoFocus
                />
                {errors.email && <span className="error-message">{errors.email}</span>}
              </div>

              <div className="modal-actions">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleClose}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={isLoading}
                >
                  {isLoading ? 'Sending...' : 'Send Reset Link'}
                </button>
              </div>
            </form>
          ) : (
            <div className="success-message">
              <div className="success-icon"></div>
              <h3>Reset Link Sent!</h3>
              <p>
                We've sent a password reset link to <strong>{email}</strong>.
                Please check your email and follow the instructions to reset your password.
              </p>
              <p className="note">
                If you don't see the email in your inbox, please check your spam folder.
              </p>
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleClose}
              >
                Back to Login
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ForgotPasswordForm;
