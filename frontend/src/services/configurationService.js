// Configuration API service
const API_BASE_URL = 'http://localhost:8000/api/v1';

export const configurationService = {
  // Get current configuration
  async getConfiguration() {
    try {
      const response = await fetch(`${API_BASE_URL}/config/configuration`);
      if (!response.ok) {
        throw new Error('Failed to load configuration');
      }
      return await response.json();
    } catch (error) {
      console.error('Error loading configuration:', error);
      throw error;
    }
  },

  // Update configuration
  async updateConfiguration(config) {
    try {
      const response = await fetch(`${API_BASE_URL}/config/configuration`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to update configuration');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error updating configuration:', error);
      throw error;
    }
  },

  // Reset configuration to defaults
  async resetConfiguration() {
    try {
      const response = await fetch(`${API_BASE_URL}/config/configuration/reset`, {
        method: 'POST',
      });
      
      if (!response.ok) {
        throw new Error('Failed to reset configuration');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error resetting configuration:', error);
      throw error;
    }
  },

  // Validate configuration
  async validateConfiguration(config) {
    try {
      const response = await fetch(`${API_BASE_URL}/config/configuration/validate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });
      
      if (!response.ok) {
        throw new Error('Failed to validate configuration');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error validating configuration:', error);
      throw error;
    }
  },

  // Get available strategies
  async getStrategies() {
    try {
      const response = await fetch(`${API_BASE_URL}/config/strategies`);
      if (!response.ok) {
        throw new Error('Failed to load strategies');
      }
      return await response.json();
    } catch (error) {
      console.error('Error loading strategies:', error);
      throw error;
    }
  },

  // Get available symbols
  async getSymbols() {
    try {
      const response = await fetch(`${API_BASE_URL}/config/symbols`);
      if (!response.ok) {
        throw new Error('Failed to load symbols');
      }
      return await response.json();
    } catch (error) {
      console.error('Error loading symbols:', error);
      throw error;
    }
  },

  // Get available exchanges
  async getExchanges() {
    try {
      const response = await fetch(`${API_BASE_URL}/config/exchanges`);
      if (!response.ok) {
        throw new Error('Failed to load exchanges');
      }
      return await response.json();
    } catch (error) {
      console.error('Error loading exchanges:', error);
      throw error;
    }
  }
};

export default configurationService;
