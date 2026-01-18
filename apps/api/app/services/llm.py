from typing import Optional
from app.config import get_settings

settings = get_settings()


class LLMService:
    def __init__(self):
        self.provider = settings.llm_provider

        if self.provider == "openai":
            from openai import OpenAI

            self.client = OpenAI(api_key=settings.openai_api_key)
        elif self.provider == "anthropic":
            from anthropic import Anthropic

            self.client = Anthropic(api_key=settings.anthropic_api_key)
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    def summarize(
        self,
        text: str,
        language: str = "ko",
        max_tokens: int = 300,
    ) -> str:
        """Summarize product description"""
        lang_name = "Korean" if language == "ko" else "English"

        prompt = f"""Summarize the following product description in {lang_name}.
Keep it concise (2-3 sentences) and highlight key features.

Product description:
{text}

Summary:"""

        return self._generate(prompt, max_tokens)

    def translate(
        self,
        text: str,
        target_language: str = "en",
        max_tokens: int = 500,
    ) -> str:
        """Translate text"""
        target = "English" if target_language == "en" else "Korean"

        prompt = f"""Translate the following text to {target}.
Only provide the translation, no explanations.

Text:
{text}

Translation:"""

        return self._generate(prompt, max_tokens)

    def generate_style_advice(
        self,
        product_info: dict,
        user_query: str,
        max_tokens: int = 500,
    ) -> str:
        """Generate style advice for a product"""
        prompt = f"""You are a fashion style assistant. Based on the product information below,
provide helpful styling advice for the user's question.

Product:
- Name: {product_info.get('name', 'Unknown')}
- Category: {product_info.get('category', 'Unknown')}
- Color: {product_info.get('color', 'Unknown')}
- Description: {product_info.get('description', 'No description')}

User question: {user_query}

Provide concise, practical styling advice:"""

        return self._generate(prompt, max_tokens)

    def _generate(self, prompt: str, max_tokens: int) -> str:
        """Generate text using the configured LLM"""
        if self.provider == "openai":
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.7,
            )
            return response.choices[0].message.content

        elif self.provider == "anthropic":
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text


def get_llm_service() -> LLMService:
    return LLMService()
