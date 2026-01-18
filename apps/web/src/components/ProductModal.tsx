import { useState, useEffect, useCallback, useRef } from 'react';
import { X, Globe, Heart, Loader2 } from 'lucide-react';
import type { Product } from '../utils/api';
import { getImageUrl, getSimilarProducts, logEvent, summarizeProduct } from '../utils/api';
import { ProductCard } from './ProductCard';

interface ProductModalProps {
  product: Product | null;
  sessionId: string;
  onClose: () => void;
  onProductClick: (product: Product) => void;
  onWishlist?: (product: Product) => void;
}

export function ProductModal({ product, sessionId, onClose, onProductClick, onWishlist }: ProductModalProps) {
  const [similarProducts, setSimilarProducts] = useState<Product[]>([]);
  const [summary, setSummary] = useState<string | null>(null);
  const [summaryLang, setSummaryLang] = useState<'ko' | 'en'>('ko');
  const [isLoadingSummary, setIsLoadingSummary] = useState(false);
  const [isLoadingSimilar, setIsLoadingSimilar] = useState(false);
  const lastViewedProductIdRef = useRef<string | null>(null);

  const loadSimilarProducts = useCallback(async (productId: string) => {
    setIsLoadingSimilar(true);
    try {
      const similar = await getSimilarProducts(productId, 4);
      setSimilarProducts(similar);
    } catch (error) {
      console.error('Failed to load similar products:', error);
      setSimilarProducts([]);
    } finally {
      setIsLoadingSimilar(false);
    }
  }, []);

  useEffect(() => {
    if (product) {
      loadSimilarProducts(product.product_id);
      setSummary(null);
      if (sessionId && lastViewedProductIdRef.current !== product.product_id) {
        logEvent({
          session_id: sessionId,
          event_type: 'view',
          product_id: product.product_id,
          meta: {
            category: product.category,
            color: product.color,
            brand: product.brand,
          },
        });
        lastViewedProductIdRef.current = product.product_id;
      }
    }
  }, [loadSimilarProducts, product, sessionId]);

  const handleSummarize = async (lang: 'ko' | 'en') => {
    if (!product) return;
    setIsLoadingSummary(true);
    setSummaryLang(lang);
    try {
      const result = await summarizeProduct(product.product_id, lang);
      setSummary(result.summary);
    } catch (error) {
      console.error('Failed to summarize:', error);
      setSummary('요약을 불러올 수 없습니다.');
    } finally {
      setIsLoadingSummary(false);
    }
  };

  if (!product) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-white rounded-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        <div className="sticky top-0 bg-white border-b px-4 py-3 flex items-center justify-between">
          <h2 className="text-lg font-semibold">상품 상세</h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6">
          <div className="grid md:grid-cols-2 gap-6">
            {/* Image */}
            <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden">
              <img
                src={getImageUrl(product.image_path)}
                alt={product.name}
                className="w-full h-full object-cover"
                onError={(e) => {
                  (e.target as HTMLImageElement).src = '/placeholder.png';
                }}
              />
            </div>

            {/* Details */}
            <div className="space-y-4">
              <div>
                <h1 className="text-2xl font-bold text-gray-900">{product.name}</h1>
                {product.brand && (
                  <p className="text-gray-600 mt-1">{product.brand}</p>
                )}
              </div>

              {product.price && (
                <p className="text-2xl font-bold text-blue-600">
                  ${product.price.toLocaleString()}
                </p>
              )}

              <div className="flex flex-wrap gap-2">
                {product.category && (
                  <span className="px-3 py-1 bg-gray-100 rounded-full text-sm">
                    {product.category}
                  </span>
                )}
                {product.subcategory && (
                  <span className="px-3 py-1 bg-gray-100 rounded-full text-sm">
                    {product.subcategory}
                  </span>
                )}
                {product.color && (
                  <span className="px-3 py-1 bg-gray-100 rounded-full text-sm">
                    {product.color}
                  </span>
                )}
              </div>

              {product.description && (
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">상품 설명</h3>
                  <p className="text-gray-600 text-sm leading-relaxed">
                    {product.description}
                  </p>
                </div>
              )}

              {/* Summary */}
              <div className="border-t pt-4">
                <div className="flex items-center gap-2 mb-2">
                  <Globe className="w-4 h-4 text-gray-500" />
                  <span className="text-sm font-medium text-gray-700">AI 요약</span>
                </div>
                <div className="flex gap-2 mb-2">
                  <button
                    onClick={() => handleSummarize('ko')}
                    disabled={isLoadingSummary}
                    className={`px-3 py-1 text-sm rounded-md transition-colors
                      ${summaryLang === 'ko' && summary
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 hover:bg-gray-200'}
                    `}
                  >
                    한국어
                  </button>
                  <button
                    onClick={() => handleSummarize('en')}
                    disabled={isLoadingSummary}
                    className={`px-3 py-1 text-sm rounded-md transition-colors
                      ${summaryLang === 'en' && summary
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 hover:bg-gray-200'}
                    `}
                  >
                    English
                  </button>
                </div>
                {isLoadingSummary ? (
                  <div className="flex items-center gap-2 text-gray-500">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span className="text-sm">요약 생성 중...</span>
                  </div>
                ) : summary ? (
                  <p className="text-sm text-gray-600 bg-gray-50 p-3 rounded-lg">
                    {summary}
                  </p>
                ) : null}
              </div>

              <div className="flex gap-3 pt-4">
                <button
                  onClick={() => onWishlist?.(product)}
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  <Heart className="w-4 h-4" />
                  찜하기
                </button>
              </div>
            </div>
          </div>

          {/* Similar Products */}
          <div className="mt-8 border-t pt-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              비슷한 상품
            </h3>
            {isLoadingSimilar ? (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {Array.from({ length: 4 }).map((_, i) => (
                  <div key={i} className="animate-pulse">
                    <div className="aspect-square bg-gray-200 rounded-lg" />
                    <div className="mt-2 h-4 bg-gray-200 rounded w-3/4" />
                  </div>
                ))}
              </div>
            ) : similarProducts.length > 0 ? (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {similarProducts.map((p) => (
                  <ProductCard
                    key={p.product_id}
                    product={p}
                    onClick={(product) => {
                      onProductClick(product);
                    }}
                  />
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-center py-4">
                비슷한 상품을 찾을 수 없습니다.
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
