import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  ApiResponse,
  User,
  TokenResponse,
  ChatQueryRequest,
  ChatQueryResponse,
  Conversation,
  Document,
  EmailMessage,
  SystemStats,
} from '@/types';

class ApiService {
  private api: AxiosInstance;
  // 使用相对路径，这样前端和后端可以在同一个端口
  private baseURL = import.meta.env.VITE_API_BASE_URL || '';

  constructor() {
    this.api = axios.create({
      baseURL: this.baseURL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // 请求拦截器 - 添加 token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // 响应拦截器 - 处理错误
    this.api.interceptors.response.use(
      (response) => response.data,
      async (error: AxiosError<ApiResponse>) => {
        if (error.response?.status === 401) {
          // Token 过期，尝试刷新
          const refreshToken = localStorage.getItem('refresh_token');
          if (refreshToken) {
            try {
              const { data } = await this.refreshToken(refreshToken);
              localStorage.setItem('access_token', data.access_token);
              // 重试原请求
              if (error.config) {
                error.config.headers.Authorization = `Bearer ${data.access_token}`;
                return this.api.request(error.config);
              }
            } catch {
              // 刷新失败，清除 token 并跳转登录
              this.clearAuth();
              window.location.href = '/login';
            }
          } else {
            this.clearAuth();
            window.location.href = '/login';
          }
        }
        return Promise.reject(error.response?.data || error.message);
      }
    );
  }

  private clearAuth() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
  }

  // ============ 认证 API ============
  async getLoginUrl(): Promise<ApiResponse<{ auth_url: string }>> {
    return this.api.get('/api/auth/login');
  }

  async handleOAuthCallback(code: string): Promise<ApiResponse<{
    user: User;
    tokens: TokenResponse;
  }>> {
    return this.api.post('/api/auth/callback', { code });
  }

  async getCurrentUser(): Promise<ApiResponse<User>> {
    return this.api.get('/api/auth/me');
  }

  async refreshToken(refreshToken: string): Promise<ApiResponse<TokenResponse>> {
    return this.api.post('/api/auth/refresh', { refresh_token: refreshToken });
  }

  async devLogin(): Promise<ApiResponse<{
    user: User;
    tokens: TokenResponse;
  }>> {
    return this.api.post('/api/auth/dev-login');
  }

  async logout(): Promise<ApiResponse> {
    return this.api.post('/api/auth/logout');
  }

  // ============ 聊天 API ============
  async sendMessage(request: ChatQueryRequest): Promise<ApiResponse<ChatQueryResponse>> {
    return this.api.post('/api/chat/query', request);
  }

  async getConversations(): Promise<ApiResponse<Conversation[]>> {
    return this.api.get('/api/chat/conversations');
  }

  async getConversationDetail(id: string): Promise<ApiResponse<Conversation>> {
    return this.api.get(`/api/chat/conversations/${id}`);
  }

  async deleteConversation(id: string): Promise<ApiResponse> {
    return this.api.delete(`/api/chat/conversations/${id}`);
  }

  // ============ 知识库 API ============
  async uploadDocument(file: File): Promise<ApiResponse<Document>> {
    const formData = new FormData();
    formData.append('file', file);
    return this.api.post('/api/knowledge/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  }

  async getDocuments(): Promise<ApiResponse<Document[]>> {
    return this.api.get('/api/knowledge/documents');
  }

  async getDocumentDetail(id: string): Promise<ApiResponse<Document>> {
    return this.api.get(`/api/knowledge/documents/${id}`);
  }

  async deleteDocument(id: string): Promise<ApiResponse> {
    return this.api.delete(`/api/knowledge/documents/${id}`);
  }

  async reprocessDocument(id: string): Promise<ApiResponse> {
    return this.api.post(`/api/knowledge/documents/${id}/process`);
  }

  async searchDocuments(query: string, topK: number = 5): Promise<ApiResponse> {
    return this.api.get('/api/knowledge/search', {
      params: { query, top_k: topK },
    });
  }

  // ============ 邮件 API ============
  async connectEmail(): Promise<ApiResponse> {
    return this.api.get('/api/email/connect');
  }

  async getEmails(limit: number = 50, category?: string): Promise<ApiResponse<EmailMessage[]>> {
    return this.api.get('/api/email/messages', {
      params: { limit, category },
    });
  }

  async getEmailDetail(id: string): Promise<ApiResponse<EmailMessage>> {
    return this.api.get(`/api/email/messages/${id}`);
  }

  async searchEmails(query: string): Promise<ApiResponse<EmailMessage[]>> {
    return this.api.get('/api/email/search', {
      params: { query },
    });
  }

  async getCalendarEvents(): Promise<ApiResponse> {
    return this.api.get('/api/email/events');
  }

  // ============ 系统 API ============
  async getSystemHealth(): Promise<ApiResponse> {
    return this.api.get('/api/system/health');
  }

  async getSystemStats(): Promise<ApiResponse<SystemStats>> {
    return this.api.get('/api/system/stats');
  }

  async getVersion(): Promise<ApiResponse<{ version: string; app_name: string }>> {
    return this.api.get('/api/system/version');
  }
}

export const apiService = new ApiService();
export default apiService;

