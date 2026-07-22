import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Alert,
  CircularProgress
} from '@mui/material';
import { CheckCircle, Error } from '@mui/icons-material';

const EmailVerification = () => {
  const { token } = useParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState('verifying'); // verifying, success, error
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      verifyEmail(token);
    } else {
      setStatus('error');
      setMessage('No verification token provided');
      setLoading(false);
    }
  }, [token]);

  const verifyEmail = async (verificationToken) => {
    try {
      setLoading(true);

      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000));

      // Mock verification logic
      if (verificationToken.length > 10) {
        setStatus('success');
        setMessage('Your email has been successfully verified! You can now log in to your account.');
      } else {
        setStatus('error');
        setMessage('Invalid or expired verification token. Please request a new verification email.');
      }
    } catch (error) {
      setStatus('error');
      setMessage('An error occurred during verification. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  const handleResendVerification = async () => {
    try {
      setLoading(true);
      // Simulate resend API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      setMessage('A new verification email has been sent to your email address.');
    } catch (error) {
      setMessage('Failed to resend verification email. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const renderContent = () => {
    if (loading && status === 'verifying') {
      return (
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2 }}>
          <CircularProgress />
          <Typography>Verifying your email...</Typography>
        </Box>
      );
    }

    if (status === 'success') {
      return (
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2 }}>
          <CheckCircle sx={{ fontSize: 64, color: 'success.main' }} />
          <Typography variant="h5" color="success.main">
            Email Verified!
          </Typography>
          <Typography align="center" color="textSecondary">
            {message}
          </Typography>
          <Button
            variant="contained"
            onClick={() => navigate('/login')}
            sx={{ mt: 2 }}
          >
            Go to Login
          </Button>
        </Box>
      );
    }

    return (
      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2 }}>
        <Error sx={{ fontSize: 64, color: 'error.main' }} />
        <Typography variant="h5" color="error.main">
          Verification Failed
        </Typography>
        <Typography align="center" color="textSecondary">
          {message}
        </Typography>
        <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
          <Button
            variant="outlined"
            onClick={handleResendVerification}
            disabled={loading}
          >
            {loading ? 'Sending...' : 'Resend Verification'}
          </Button>
          <Button
            variant="contained"
            onClick={() => navigate('/login')}
          >
            Back to Login
          </Button>
        </Box>
      </Box>
    );
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        bgcolor: 'grey.100',
        p: 2
      }}
    >
      <Card sx={{ maxWidth: 500, width: '100%' }}>
        <CardContent sx={{ p: 4 }}>
          <Typography variant="h4" align="center" gutterBottom>
            Email Verification
          </Typography>

          {renderContent()}

          {status === 'error' && (
            <Alert severity="error" sx={{ mt: 2 }}>
              If you continue to have problems, please contact support.
            </Alert>
          )}
        </CardContent>
      </Card>
    </Box>
  );
};

export default EmailVerification;
