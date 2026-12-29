import axios from 'axios';
import type { ApiResponse } from '../types';

export const analyzeWaste = async (profile: any): Promise<ApiResponse> => {
  const response = await axios.post("/api/recommend", profile);
  return response.data;
};
