import api from './api';

class LoanService {
  async getLoans() {
    try {
      const response = await api.get('/loans');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch loans');
    }
  }

  async getLoanById(loanId) {
    try {
      const response = await api.get(`/loans/${loanId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch loan details');
    }
  }

  async applyForLoan(loanData) {
    try {
      const response = await api.post('/loans/apply', loanData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Loan application failed');
    }
  }

  async getRepaymentSchedule(loanId) {
    try {
      const response = await api.get(`/loans/${loanId}/schedule`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch repayment schedule');
    }
  }

  async makePayment(loanId, paymentData) {
    try {
      const response = await api.post(`/loans/${loanId}/payments`, paymentData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Payment failed');
    }
  }
}

export default new LoanService();
