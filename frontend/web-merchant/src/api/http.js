import axios from 'axios';
import { clearWebSession, getWebToken } from '../utils/auth';

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000/api',
  timeout: Number(import.meta.env.VITE_API_TIMEOUT || 65000),
});

http.interceptors.request.use((config) => {
  const token = getWebToken();
  if (token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

http.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error?.response?.status === 401) {
      clearWebSession();
    }

    const message =
      error?.response?.data?.message ||
      error?.message ||
      '请求失败，请检查后端服务是否已启动';
    return Promise.reject(new Error(message));
  }
);

export default http;
