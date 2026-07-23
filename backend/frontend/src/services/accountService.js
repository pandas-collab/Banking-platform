import api from './api';

class AccountService {
  async getAccounts() {
    try {
      const response = await api.get('/accounts');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch accounts');
    }
  }

  async getAccountById(accountId) {
    try {
      const response = await api.get(`/accounts/${accountId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch account details');
    }
  }

  async createAccount(accountData) {
    try {
      const response = await api.post('/accounts', accountData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to create account');
    }
  }

  async updateAccount(accountId, updateData) {
    try {
      const response = await api.put(`/accounts/${accountId}`, updateData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to update account');
    }
  }

  async deleteAccount(accountId) {
    try {
      const response = await api.delete(`/accounts/${accountId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to delete account');
    }
  }

  async getAccountBalance(accountId) {
    try {
      const response = await api.get(`/accounts/${accountId}/balance`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch account balance');
    }
  }

  async transfer(transferData) {
    try {
      const response = await api.post('/accounts/transfer', transferData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Transfer failed');
    }
  }

  async getAccountStatements(accountId, params = {}) {
    try {
      const response = await api.get(`/accounts/${accountId}/statements`, { params });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch statements');
    }
  }
}

export default new AccountService();
