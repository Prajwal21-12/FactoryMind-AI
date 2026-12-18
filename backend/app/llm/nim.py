from openai import AsyncOpenAI
from app.llm.provider import LLMProvider

class NVIDIAProvider(LLMProvider):
    """OpenAI-compatible NVIDIA NIM provider; model ID is configurable."""
    def __init__(self, api_key: str, base_url: str, model: str):
        if not api_key or not model:
            raise ValueError("NVIDIA_API_KEY and NVIDIA_MODEL are required for NIM mode")
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role":"system","content":system_prompt},
                      {"role":"user","content":user_prompt}],
            temperature=0.2, max_tokens=500)
        return response.choices[0].message.content or ""
