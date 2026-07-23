import api from './api';

class CardService {
  async getCards() {
    try {
      const response = await api.get('/cards');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch cards');
    }
  }

  async getCardById(cardId) {
    try {
      const response = await api.get(`/cards/${cardId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch card details');
    }
  }

  async createCard(cardData) {
    try {
      const response = await api.post('/cards', cardData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to create card');
    }
  }

  async blockCard(cardId, reason) {
    try {
      const response = await api.post(`/cards/${cardId}/block`, { reason });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to block card');
    }
  }

  async unblockCard(cardId) {
    try {
      const response = await api.post(`/cards/${cardId}/unblock`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to unblock card');
    }
  }

  async setCardPin(cardId, pinData) {
    try {
      const response = await api.post(`/cards/${cardId}/pin`, pinData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to set PIN');
    }
  }

  async getCardTransactions(cardId, params = {}) {
    try {
      const response = await api.get(`/cards/${cardId}/transactions`, { params });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to fetch card transactions');
    }
  }

  async updateCardLimits(cardId, limits) {
    try {
      const response = await api.put(`/cards/${cardId}/limits`, limits);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to update card limits');
    }
  }

  async requestReplacement(cardId, reason) {
    try {
      const response = await api.post(`/cards/${cardId}/replace`, { reason });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.message || 'Failed to request card replacement');
    }
  }
}

export default new CardService();
