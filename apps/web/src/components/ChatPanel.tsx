import { useState, useRef, useEffect } from 'react';
import { Send, MessageSquare, X, Loader2 } from 'lucide-react';
import type { ChatMessage, Product } from '../utils/api';
import { getImageUrl, sendChatMessage } from '../utils/api';

interface ChatPanelProps {
  sessionId: string;
  isOpen: boolean;
  onClose: () => void;
  onProductClick?: (product: Product) => void;
}

type UIMessage = ChatMessage & { products?: Product[] };

export function ChatPanel({ sessionId, isOpen, onClose, onProductClick }: ChatPanelProps) {
  const [messages, setMessages] = useState<UIMessage[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    setMessages((prev) => [...prev, { role: 'user', content: userMessage }]);
    setIsLoading(true);

    try {
      const historyForApi: ChatMessage[] = messages.map((m) => ({
        role: m.role,
        content: m.content,
      }));
      const response = await sendChatMessage(userMessage, sessionId, historyForApi);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: response.message,
          products: response.products?.length ? response.products : undefined,
        },
      ]);
    } catch (error) {
      console.error('Chat error:', error);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: '죄송합니다. 오류가 발생했습니다. 다시 시도해주세요.' },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed bottom-4 right-4 w-96 h-[500px] bg-white rounded-xl shadow-xl flex flex-col z-50 border">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b bg-blue-600 text-white rounded-t-xl">
        <div className="flex items-center gap-2">
          <MessageSquare className="w-5 h-5" />
          <span className="font-semibold">스타일 어시스턴트</span>
        </div>
        <button
          onClick={onClose}
          className="p-1 hover:bg-blue-700 rounded transition-colors"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-8">
            <MessageSquare className="w-12 h-12 mx-auto text-gray-300 mb-2" />
            <p className="text-sm">
              안녕하세요! 스타일 어시스턴트입니다.
              <br />
              패션 관련 질문을 해주세요.
            </p>
            <div className="mt-4 space-y-2 text-xs">
              <p className="text-gray-400">예시 질문:</p>
              <button
                onClick={() => setInput('검정 후디랑 어울리는 코디 추천해줘')}
                className="block w-full px-3 py-2 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors text-gray-600"
              >
                "검정 후디랑 어울리는 코디 추천해줘"
              </button>
              <button
                onClick={() => setInput('캐주얼한 봄 코디 추천해줘')}
                className="block w-full px-3 py-2 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors text-gray-600"
              >
                "캐주얼한 봄 코디 추천해줘"
              </button>
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] px-4 py-2 rounded-xl text-sm
                ${msg.role === 'user'
                  ? 'bg-blue-600 text-white rounded-br-none'
                  : 'bg-gray-100 text-gray-800 rounded-bl-none'
                }
              `}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
              {msg.role === 'assistant' && msg.products && msg.products.length > 0 && (
                <div className="mt-3 space-y-2">
                  {msg.products.slice(0, 3).map((p) => (
                    <button
                      key={p.product_id}
                      type="button"
                      onClick={() => onProductClick?.(p)}
                      className="w-full flex items-center gap-3 p-2 bg-white rounded-lg border hover:bg-gray-50 transition-colors text-left"
                    >
                      <img
                        src={getImageUrl(p.image_path)}
                        alt={p.name}
                        className="w-12 h-12 rounded-md object-cover bg-gray-100 flex-shrink-0"
                        onError={(e) => {
                          (e.target as HTMLImageElement).src = '/placeholder.png';
                        }}
                      />
                      <div className="min-w-0">
                        <div className="text-sm font-medium text-gray-900 truncate">
                          {p.name}
                        </div>
                        <div className="text-xs text-gray-500 truncate">
                          {[p.brand, p.category, p.color].filter(Boolean).join(' · ')}
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 px-4 py-2 rounded-xl rounded-bl-none">
              <Loader2 className="w-5 h-5 animate-spin text-gray-500" />
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="p-4 border-t">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="메시지를 입력하세요..."
            className="flex-1 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none text-sm"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </form>
    </div>
  );
}
