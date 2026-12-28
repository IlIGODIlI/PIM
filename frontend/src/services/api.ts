import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(undefined, (error) => {
  const isLogin = error.config?.url === '/auth/login';
  if (error.response?.status === 401 && !isLogin) {
    localStorage.removeItem('token');
    window.location.assign('/');
  }
  return Promise.reject(error);
});

export const errorMessage = (error: any, fallback: string): string => {
  const detail = error?.response?.data?.detail;
  return typeof detail === 'string' ? detail : fallback;
};

// A plain link can't send the login token, so fetch the file and open it from memory
export const openPdf = async (path: string) => {
  const tab = window.open('', '_blank'); // opened before waiting, or the browser blocks it
  try {
    const { data } = await api.get(path, { responseType: 'blob' });
    const url = URL.createObjectURL(data);
    if (tab) tab.location.href = url;
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  } catch {
    tab?.close();
    alert('That document is not available yet.');
  }
};

export default api;
