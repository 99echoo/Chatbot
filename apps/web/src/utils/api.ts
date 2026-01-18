import axios from 'axios';

// Use empty string for development (proxy handles routing) or explicit URL for production
const API_BASE_URL = import.meta.env.VITE_API_URL || '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface Product {
  id: number;
  product_id: string;
  name: string;
  category: string | null;
  subcategory: string | null;
  color: string | null;
  brand: string | null;
  price: number | null;
  description: string | null;
  image_path: string | null;
  created_at: string;
  similarity_score?: number;
}

export interface SearchResponse {
  products: Product[];
  total: number;
  query_embedding_time_ms: number;
  search_time_ms: number;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface ChatResponse {
  message: string;
  tool_calls: Array<{ tool: string; args: unknown }>;
  products: Product[];
}

// Search API
export const searchByText = async (
  query: string,
  options: {
    limit?: number;
    category?: string;
    color?: string;
    brand?: string;
    session_id?: string;
  } = {}
): Promise<SearchResponse> => {
  const response = await api.post('/api/search/text', {
    query,
    limit: options.limit || 10,
    category: options.category,
    color: options.color,
    brand: options.brand,
    session_id: options.session_id,
  });
  return response.data;
};

export const searchByImage = async (
  file: File,
  options: {
    limit?: number;
    category?: string;
    color?: string;
    brand?: string;
    session_id?: string;
  } = {}
): Promise<SearchResponse> => {
  const formData = new FormData();
  formData.append('image', file);
  formData.append('limit', String(options.limit || 10));
  if (options.category) formData.append('category', options.category);
  if (options.color) formData.append('color', options.color);
  if (options.brand) formData.append('brand', options.brand);
  if (options.session_id) formData.append('session_id', options.session_id);

  const response = await api.post('/api/search/image', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

// Products API
export const getProduct = async (productId: string): Promise<Product> => {
  const response = await api.get(`/api/products/${productId}`);
  return response.data;
};

export const getSimilarProducts = async (
  productId: string,
  limit = 5
): Promise<Product[]> => {
  const response = await api.get(`/api/products/${productId}/similar`, {
    params: { limit },
  });
  return response.data;
};

export const listProducts = async (options: {
  category?: string;
  color?: string;
  brand?: string;
  limit?: number;
  offset?: number;
} = {}): Promise<Product[]> => {
  const response = await api.get('/api/products/', { params: options });
  return response.data;
};

export const getCategories = async (): Promise<string[]> => {
  const response = await api.get('/api/products/categories/list');
  return response.data;
};

export const getColors = async (): Promise<string[]> => {
  const response = await api.get('/api/products/colors/list');
  return response.data;
};

export const getBrands = async (): Promise<string[]> => {
  const response = await api.get('/api/products/brands/list');
  return response.data;
};

// Events API
export const logEvent = async (event: {
  session_id: string;
  event_type: string;
  product_id?: string;
  meta?: Record<string, unknown>;
}): Promise<void> => {
  await api.post('/api/events/', event);
};

// Chat API
export const sendChatMessage = async (
  message: string,
  sessionId: string,
  history: ChatMessage[] = []
): Promise<ChatResponse> => {
  const response = await api.post('/api/chat/', {
    message,
    session_id: sessionId,
    history,
  });
  return response.data;
};

export const summarizeProduct = async (
  productId: string,
  language: 'ko' | 'en' = 'ko'
): Promise<{ product_id: string; summary: string; language: string }> => {
  const response = await api.post('/api/chat/summarize', {
    product_id: productId,
    language,
  });
  return response.data;
};

export const translateText = async (
  text: string,
  targetLanguage: 'ko' | 'en' = 'en'
): Promise<{ original_text: string; translated_text: string; target_language: string }> => {
  const response = await api.post('/api/chat/translate', {
    text,
    target_language: targetLanguage,
  });
  return response.data;
};

// Get image URL
export const getImageUrl = (imagePath: string | null): string => {
  if (!imagePath) return '/placeholder.png';
  if (imagePath.startsWith('http')) return imagePath;
  if (imagePath.startsWith('/')) return imagePath;
  if (imagePath.startsWith('images/')) return `/${imagePath}`;
  // Use relative URL for proxy in development
  return `/images/${imagePath}`;
};

export default api;
