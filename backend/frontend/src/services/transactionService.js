import api from './api';

class TransactionService {
  async getTransactions(params = {}) {
    try {
      const response = await api.get('/transactions', { params });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch transactions');
    }
  }

  async getTransactionById(transactionId) {
    try {
      const response = await api.get(`/transactions/${transactionId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch transaction details');
    }
  }

  async createTransaction(transactionData) {
    try {
      const response = await api.post('/transactions', transactionData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Transaction failed');
    }
  }

  async getAccountTransactions(accountId, params = {}) {
    try {
      const response = await api.get(`/accounts/${accountId}/transactions`, { params });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch account transactions');
    }
  }
}

export default new TransactionService();
