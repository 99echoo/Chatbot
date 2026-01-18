import { Heart } from 'lucide-react';
import type { Product } from '../utils/api';
import { getImageUrl } from '../utils/api';

interface ProductCardProps {
  product: Product;
  onClick: (product: Product) => void;
  onWishlist?: (product: Product) => void;
}

export function ProductCard({ product, onClick, onWishlist }: ProductCardProps) {
  const handleWishlist = (e: React.MouseEvent) => {
    e.stopPropagation();
    onWishlist?.(product);
  };

  return (
    <div
      onClick={() => onClick(product)}
      className="bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow cursor-pointer overflow-hidden group"
    >
      <div className="relative aspect-square bg-gray-100">
        <img
          src={getImageUrl(product.image_path)}
          alt={product.name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          onError={(e) => {
            (e.target as HTMLImageElement).src = '/placeholder.png';
          }}
        />
        {product.similarity_score !== undefined && (
          <div className="absolute top-2 left-2 px-2 py-1 bg-blue-600 text-white text-xs rounded-full">
            {Math.round(product.similarity_score * 100)}% 일치
          </div>
        )}
        {onWishlist && (
          <button
            onClick={handleWishlist}
            className="absolute top-2 right-2 p-2 bg-white rounded-full shadow-sm hover:bg-gray-100 transition-colors"
          >
            <Heart className="w-4 h-4 text-gray-600" />
          </button>
        )}
      </div>
      <div className="p-3">
        <h3 className="font-medium text-gray-900 truncate">{product.name}</h3>
        <div className="mt-1 flex items-center gap-2 text-sm text-gray-500">
          {product.category && (
            <span className="px-2 py-0.5 bg-gray-100 rounded-full text-xs">
              {product.category}
            </span>
          )}
          {product.color && (
            <span className="px-2 py-0.5 bg-gray-100 rounded-full text-xs">
              {product.color}
            </span>
          )}
        </div>
        {product.brand && (
          <p className="mt-1 text-sm text-gray-600">{product.brand}</p>
        )}
        {product.price && (
          <p className="mt-2 font-semibold text-gray-900">
            ${product.price.toLocaleString()}
          </p>
        )}
      </div>
    </div>
  );
}
