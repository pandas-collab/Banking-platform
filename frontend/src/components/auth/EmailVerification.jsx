import React, { useState, useEffect } from 'react';

const EmailVerification = ({ email, onVerify, onResendOTP, isLoading = false }) => {
  const [otpCode, setOtpCode] = useState(['', '', '', '', '', '']);
  const [errors, setErrors] = useState({});
  const [resendTimer, setResendTimer] = useState(30);
  const [canResend, setCanResend] = useState(false);

  useEffect(() => {
    if (resendTimer > 0) {
      const timer = setTimeout(() => {
        setResendTimer(prev => prev - 1);
      }, 1000);
      return () => clearTimeout(timer);
    } else {
      setCanResend(true);
    }
  }, [resendTimer]);

  const handleOtpChange = (index, value) => {
    if (value.length > 1) return; // Prevent multiple characters

    const newOtpCode = [...otpCode];
    newOtpCode[index] = value;
    setOtpCode(newOtpCode);

    // Auto-focus next input
    if (value && index < 5) {
      const nextInput = document.getElementById(`otp-${index + 1}`);
      if (nextInput) nextInput.focus();
    }

    // Clear errors when user types
    if (errors.otp) {
      setErrors(prev => ({ ...prev, otp: '' }));
    }
  };

  const handleKeyDown = (index, e) => {
    // Handle backspace to move to previous input
    if (e.key === 'Backspace' && !otpCode[index] && index > 0) {
      const prevInput = document.getElementById(`otp-${index - 1}`);
      if (prevInput) prevInput.focus();
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const otp = otpCode.join('');

    if (otp.length !== 6) {
      setErrors({ otp: 'Please enter the complete 6-digit OTP code' });
      return;
    }

    if (!/^\d{6}$/.test(otp)) {
      setErrors({ otp: 'OTP should contain only numbers' });
      return;
    }

    onVerify(otp);
  };

  const handleResend = () => {
    if (canResend) {
      setResendTimer(30);
      setCanResend(false);
      setOtpCode(['', '', '', '', '', '']);
      setErrors({});
      onResendOTP();
    }
  };

  return (
    <div className="email-verification">
      <div className="verification-header">
        <h2>Verify Your Email</h2>
        <p>We've sent a 6-digit verification code to</p>
        <p className="email-display"><strong>{email}</strong></p>
        <p>Please enter the code below to complete your registration.</p>
      </div>

      <form onSubmit={handleSubmit} className="otp-form">
        <div className="otp-input-group">
          {otpCode.map((digit, index) => (
            <input
              key={index}
              id={`otp-${index}`}
              type="text"
              inputMode="numeric"
              pattern="[0-9]*"
              maxLength="1"
              value={digit}
              onChange={(e) => handleOtpChange(index, e.target.value)}
              onKeyDown={(e) => handleKeyDown(index, e)}
              className={`otp-input ${errors.otp ? 'error' : ''}`}
              placeholder="0"
            />
          ))}
        </div>

        {errors.otp && <div className="error-message">{errors.otp}</div>}

        <button
          type="submit"
          className="btn btn-primary verify-btn"
          disabled={isLoading}
        >
          {isLoading ? 'Verifying...' : 'Verify Email'}
        </button>
      </form>

      <div className="resend-section">
        <p>Didn't receive the code?</p>
        <button
          type="button"
          onClick={handleResend}
          className={`btn btn-link resend-btn ${!canResend ? 'disabled' : ''}`}
          disabled={!canResend}
        >
          {canResend ? 'Resend OTP' : `Resend in ${resendTimer}s`}
        </button>
      </div>

      <div className="back-to-login">
        <button
          type="button"
          onClick={() => window.location.href = '/login'}
          className="btn btn-link"
        >
          Back to Login
        </button>
      </div>
    </div>
  );
};

export default EmailVerification;
