import axios from 'axios';
import type { ApiResponse } from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? '' : 'http://localhost:8000');

export const analyzeWaste = async (profile: any): Promise<ApiResponse> => {
  const response = await axios.post(`${API_BASE}/api/recommend`, profile);
  return response.data;
};
