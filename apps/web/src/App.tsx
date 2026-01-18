import { useState, useCallback, useEffect, useRef } from 'react';
import { MessageSquare, Image, Search as SearchIcon } from 'lucide-react';
import { SearchBar } from './components/SearchBar';
import { ImageUpload } from './components/ImageUpload';
import { ProductGrid } from './components/ProductGrid';
import { ProductModal } from './components/ProductModal';
import { ChatPanel } from './components/ChatPanel';
import { useSession } from './hooks/useSession';
import {
  searchByText,
  searchByImage,
  logEvent,
  getBrands,
  getCategories,
  getColors,
} from './utils/api';
import type { Product, SearchResponse } from './utils/api';

type SearchMode = 'text' | 'image';

function App() {
  const { sessionId } = useSession();
  const [searchMode, setSearchMode] = useState<SearchMode>('text');
  const [products, setProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [searchStats, setSearchStats] = useState<{
    total: number;
    embeddingTime: number;
    searchTime: number;
  } | null>(null);
  const [filters, setFilters] = useState<{
    category: string;
    color: string;
    brand: string;
  }>({ category: '', color: '', brand: '' });
  const [filterOptions, setFilterOptions] = useState<{
    categories: string[];
    colors: string[];
    brands: string[];
  }>({ categories: [], colors: [], brands: [] });

  const didLoadFilterOptions = useRef(false);

  useEffect(() => {
    if (didLoadFilterOptions.current) return;
    didLoadFilterOptions.current = true;

    Promise.all([getCategories(), getColors(), getBrands()])
      .then(([categories, colors, brands]) => {
        setFilterOptions({ categories, colors, brands });
      })
      .catch((error) => {
        console.error('Failed to load filter options:', error);
      });
  }, []);

  const handleSearchResponse = (response: SearchResponse) => {
    setProducts(response.products);
    setSearchStats({
      total: response.total,
      embeddingTime: response.query_embedding_time_ms,
      searchTime: response.search_time_ms,
    });
  };

  const handleTextSearch = useCallback(async (query: string) => {
    setIsLoading(true);
    try {
      const response = await searchByText(query, {
        session_id: sessionId,
        category: filters.category || undefined,
        color: filters.color || undefined,
        brand: filters.brand || undefined,
      });
      handleSearchResponse(response);

      // Log search event
      if (sessionId) {
        logEvent({
          session_id: sessionId,
          event_type: 'search',
          meta: {
            query,
            type: 'text',
            ...(filters.category ? { category: filters.category } : {}),
            ...(filters.color ? { color: filters.color } : {}),
            ...(filters.brand ? { brand: filters.brand } : {}),
          },
        });
      }
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setIsLoading(false);
    }
  }, [filters.brand, filters.category, filters.color, sessionId]);

  const handleImageSearch = useCallback(async (file: File) => {
    setIsLoading(true);
    try {
      const response = await searchByImage(file, {
        session_id: sessionId,
        category: filters.category || undefined,
        color: filters.color || undefined,
        brand: filters.brand || undefined,
      });
      handleSearchResponse(response);

      // Log search event
      if (sessionId) {
        logEvent({
          session_id: sessionId,
          event_type: 'search',
          meta: {
            type: 'image',
            filename: file.name,
            ...(filters.category ? { category: filters.category } : {}),
            ...(filters.color ? { color: filters.color } : {}),
            ...(filters.brand ? { brand: filters.brand } : {}),
          },
        });
      }
    } catch (error) {
      console.error('Image search failed:', error);
    } finally {
      setIsLoading(false);
    }
  }, [filters.brand, filters.category, filters.color, sessionId]);

  const handleProductClick = useCallback((product: Product) => {
    setSelectedProduct(product);

    // Log click event
    if (sessionId) {
      logEvent({
        session_id: sessionId,
        event_type: 'click',
        product_id: product.product_id,
        meta: {
          category: product.category,
          color: product.color,
          brand: product.brand,
        },
      });
    }
  }, [sessionId]);

  const handleWishlist = useCallback((product: Product) => {
    // Log wishlist event
    if (sessionId) {
      logEvent({
        session_id: sessionId,
        event_type: 'wishlist',
        product_id: product.product_id,
        meta: {
          category: product.category,
          color: product.color,
          brand: product.brand,
        },
      });
    }
  }, [sessionId]);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-xl font-bold text-gray-900">
              Fashion AI Search
            </h1>
            <button
              onClick={() => setIsChatOpen(true)}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              <MessageSquare className="w-4 h-4" />
              스타일 어시스턴트
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Search Mode Toggle */}
        <div className="flex justify-center mb-6">
          <div className="inline-flex bg-white rounded-lg p-1 shadow-sm">
            <button
              onClick={() => setSearchMode('text')}
              className={`flex items-center gap-2 px-4 py-2 rounded-md transition-colors
                ${searchMode === 'text'
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-600 hover:bg-gray-100'
                }
              `}
            >
              <SearchIcon className="w-4 h-4" />
              텍스트 검색
            </button>
            <button
              onClick={() => setSearchMode('image')}
              className={`flex items-center gap-2 px-4 py-2 rounded-md transition-colors
                ${searchMode === 'image'
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-600 hover:bg-gray-100'
                }
              `}
            >
              <Image className="w-4 h-4" />
              이미지 검색
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="max-w-4xl mx-auto mb-6">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <label className="text-sm text-gray-700">
              카테고리
              <select
                className="mt-1 w-full px-3 py-2 bg-white border border-gray-300 rounded-lg text-gray-900"
                value={filters.category}
                onChange={(e) =>
                  setFilters((prev) => ({ ...prev, category: e.target.value }))
                }
                disabled={isLoading}
              >
                <option value="">전체</option>
                {filterOptions.categories.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </label>

            <label className="text-sm text-gray-700">
              색상
              <select
                className="mt-1 w-full px-3 py-2 bg-white border border-gray-300 rounded-lg text-gray-900"
                value={filters.color}
                onChange={(e) =>
                  setFilters((prev) => ({ ...prev, color: e.target.value }))
                }
                disabled={isLoading}
              >
                <option value="">전체</option>
                {filterOptions.colors.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </label>

            <label className="text-sm text-gray-700">
              브랜드
              <select
                className="mt-1 w-full px-3 py-2 bg-white border border-gray-300 rounded-lg text-gray-900"
                value={filters.brand}
                onChange={(e) =>
                  setFilters((prev) => ({ ...prev, brand: e.target.value }))
                }
                disabled={isLoading}
              >
                <option value="">전체</option>
                {filterOptions.brands.map((b) => (
                  <option key={b} value={b}>
                    {b}
                  </option>
                ))}
              </select>
            </label>
          </div>

          {(filters.category || filters.color || filters.brand) && (
            <div className="mt-3 flex justify-end">
              <button
                onClick={() => setFilters({ category: '', color: '', brand: '' })}
                className="text-sm text-gray-600 hover:text-gray-900"
                disabled={isLoading}
              >
                필터 초기화
              </button>
            </div>
          )}
        </div>

        {/* Search Input */}
        <div className="mb-8">
          {searchMode === 'text' ? (
            <SearchBar onSearch={handleTextSearch} isLoading={isLoading} />
          ) : (
            <ImageUpload onImageSelect={handleImageSearch} isLoading={isLoading} />
          )}
        </div>

        {/* Search Stats */}
        {searchStats && (
          <div className="text-center text-sm text-gray-500 mb-4">
            {searchStats.total}개 결과 | 임베딩: {searchStats.embeddingTime.toFixed(0)}ms | 검색: {searchStats.searchTime.toFixed(0)}ms
          </div>
        )}

        {/* Product Grid */}
        <ProductGrid
          products={products}
          onProductClick={handleProductClick}
          onWishlist={handleWishlist}
          isLoading={isLoading}
          emptyMessage={
            searchMode === 'text'
              ? '검색어를 입력해주세요'
              : '이미지를 업로드해주세요'
          }
        />
      </main>

      {/* Product Modal */}
      <ProductModal
        product={selectedProduct}
        onClose={() => setSelectedProduct(null)}
        onProductClick={handleProductClick}
        onWishlist={handleWishlist}
        sessionId={sessionId}
      />

      {/* Chat Panel */}
      <ChatPanel
        sessionId={sessionId}
        isOpen={isChatOpen}
        onClose={() => setIsChatOpen(false)}
        onProductClick={handleProductClick}
      />

      {/* Chat FAB (when closed) */}
      {!isChatOpen && (
        <button
          onClick={() => setIsChatOpen(true)}
          className="fixed bottom-4 right-4 w-14 h-14 bg-blue-600 text-white rounded-full shadow-lg hover:bg-blue-700 transition-colors flex items-center justify-center"
        >
          <MessageSquare className="w-6 h-6" />
        </button>
      )}
    </div>
  );
}

export default App;
