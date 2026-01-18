from typing import Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from sqlalchemy.orm import Session

from app.config import get_settings
from app.services.search import SearchService
from app.services.llm import LLMService
from app.models.product import Product

settings = get_settings()


def create_agent_tools(db: Session):
    """Create tools for the style assistant agent"""
    search_service = SearchService(db)
    llm_service = LLMService()

    def _product_to_dict(p) -> dict[str, Any]:
        return {
            "id": p.id,
            "product_id": p.product_id,
            "name": p.name,
            "category": p.category,
            "subcategory": p.subcategory,
            "color": p.color,
            "brand": p.brand,
            "price": p.price,
            "description": p.description,
            "image_path": p.image_path,
            "created_at": p.created_at.isoformat() if getattr(p, "created_at", None) else None,
            "similarity_score": p.similarity_score,
        }

    @tool
    def search_products_by_text(query: str, limit: int = 5) -> dict[str, Any]:
        """Search for fashion products using a text description.
        Use this when the user describes what they're looking for in words.

        Args:
            query: Natural language description of the product (e.g., "black minimal hoodie")
            limit: Maximum number of results to return
        """
        result = search_service.search_by_text(query=query, limit=limit)
        products = [_product_to_dict(p) for p in result.products]
        return {
            "query": query,
            "limit": limit,
            "total": result.total,
            "products": products,
        }

    @tool
    def get_product_details(product_id: str) -> dict[str, Any]:
        """Get detailed information about a specific product.

        Args:
            product_id: The unique identifier of the product
        """
        product = db.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            return {"product_id": product_id, "found": False, "product": None}

        return {
            "product_id": product_id,
            "found": True,
            "product": {
                "product_id": product.product_id,
                "name": product.name,
                "category": product.category,
                "subcategory": product.subcategory,
                "color": product.color,
                "brand": product.brand,
                "price": float(product.price) if product.price else None,
                "description": product.description,
                "image_path": product.image_path,
            },
        }

    @tool
    def get_similar_products(product_id: str, limit: int = 5) -> dict[str, Any]:
        """Find products similar to a given product.
        Use this for "complete the look" or "you might also like" recommendations.

        Args:
            product_id: The unique identifier of the reference product
            limit: Maximum number of similar products to return
        """
        similar = search_service.get_similar_products(product_id, limit)
        products = [_product_to_dict(p) for p in similar]
        return {
            "product_id": product_id,
            "limit": limit,
            "total": len(products),
            "products": products,
        }

    @tool
    def summarize_product(product_id: str, language: str = "ko") -> str:
        """Generate a concise summary of a product in Korean or English.

        Args:
            product_id: The unique identifier of the product
            language: Target language - "ko" for Korean, "en" for English
        """
        product = db.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            return f"Product {product_id} not found."

        text_to_summarize = f"{product.name}. {product.description or ''}"
        summary = llm_service.summarize(text_to_summarize, language)
        return f"Summary ({language}): {summary}"

    @tool
    def get_styling_advice(product_id: str, question: str) -> str:
        """Get styling advice for a specific product.
        Use this when users ask how to style or wear a product.

        Args:
            product_id: The unique identifier of the product
            question: The user's specific styling question
        """
        product = db.query(Product).filter(Product.product_id == product_id).first()
        if not product:
            return f"Product {product_id} not found."

        product_info = {
            "name": product.name,
            "category": product.category,
            "color": product.color,
            "description": product.description,
        }
        advice = llm_service.generate_style_advice(product_info, question)
        return advice

    return [
        search_products_by_text,
        get_product_details,
        get_similar_products,
        summarize_product,
        get_styling_advice,
    ]


class StyleAssistantAgent:
    def __init__(self, db: Session):
        self.db = db
        self.tools = create_agent_tools(db)
        self._setup_agent()

    def _setup_agent(self):
        """Initialize the LangChain agent"""
        # Select LLM based on config
        if settings.llm_provider == "openai":
            llm = ChatOpenAI(
                model="gpt-4-turbo-preview",
                api_key=settings.openai_api_key,
                temperature=0.7,
            )
        else:
            llm = ChatAnthropic(
                model="claude-3-haiku-20240307",
                api_key=settings.anthropic_api_key,
                temperature=0.7,
            )

        # System prompt for the style assistant
        system_prompt = """You are a helpful fashion style assistant for a multimodal fashion search platform.
You help users find products, get styling advice, and explore fashion options.

Your capabilities:
1. Search for products by text description
2. Get detailed product information
3. Find similar products for "complete the look" suggestions
4. Summarize products in Korean or English
5. Provide styling advice

Guidelines:
- Be friendly and helpful
- Give concise, practical fashion advice
- When recommending products, explain why they match the user's needs
- If you're not sure about something, ask for clarification
- Always use the available tools to provide accurate information

Respond in the same language the user uses (Korean or English)."""

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )

        agent = create_openai_tools_agent(llm, self.tools, prompt)
        self.executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            return_intermediate_steps=True,
        )

    def chat(self, message: str, history: list[dict] = None) -> dict[str, Any]:
        """Process a chat message and return the response"""
        chat_history = []
        if history:
            for msg in history:
                if msg["role"] == "user":
                    chat_history.append(("human", msg["content"]))
                else:
                    chat_history.append(("assistant", msg["content"]))

        result = self.executor.invoke(
            {
                "input": message,
                "chat_history": chat_history,
            }
        )

        tool_calls: list[dict[str, Any]] = []
        products: list[dict[str, Any]] = []

        for step in result.get("intermediate_steps", []) or []:
            if not isinstance(step, (tuple, list)) or len(step) != 2:
                continue
            action, observation = step

            tool_name = getattr(action, "tool", None)
            tool_input = getattr(action, "tool_input", None)
            if tool_name:
                tool_calls.append({"tool": tool_name, "args": tool_input})

            if isinstance(observation, dict) and isinstance(observation.get("products"), list):
                products.extend(observation["products"])

        if products:
            seen: set[str] = set()
            deduped: list[dict[str, Any]] = []
            for p in products:
                product_id = str(p.get("product_id", ""))
                if not product_id or product_id in seen:
                    continue
                seen.add(product_id)
                deduped.append(p)
            products = deduped

        return {
            "message": result["output"],
            "tool_calls": tool_calls,
            "products": products,
        }
