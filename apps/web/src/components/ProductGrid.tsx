import type { Product } from '../utils/api';
import { ProductCard } from './ProductCard';

interface ProductGridProps {
  products: Product[];
  onProductClick: (product: Product) => void;
  onWishlist?: (product: Product) => void;
  isLoading?: boolean;
  emptyMessage?: string;
}

export function ProductGrid({
  products,
  onProductClick,
  onWishlist,
  isLoading,
  emptyMessage = '검색 결과가 없습니다',
}: ProductGridProps) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {Array.from({ length: 8 }).map((_, i) => (
          <div key={i} className="animate-pulse">
            <div className="aspect-square bg-gray-200 rounded-lg" />
            <div className="mt-2 h-4 bg-gray-200 rounded w-3/4" />
            <div className="mt-1 h-3 bg-gray-200 rounded w-1/2" />
          </div>
        ))}
      </div>
    );
  }

  if (products.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
      {products.map((product) => (
        <ProductCard
          key={product.product_id}
          product={product}
          onClick={onProductClick}
          onWishlist={onWishlist}
        />
      ))}
    </div>
  );
}
