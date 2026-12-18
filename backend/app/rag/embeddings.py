from __future__ import annotations
import hashlib
import math
from abc import ABC, abstractmethod
from openai import AsyncOpenAI

class EmbeddingProvider(ABC):
    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError

class LocalHashEmbeddingProvider(EmbeddingProvider):
    """Offline deterministic hashed bag-of-words embeddings; no model download required."""
    def __init__(self, dimensions: int = 256):
        self.dimensions = dimensions
    async def embed(self, texts: list[str]) -> list[list[float]]:
        vectors=[]
        for text in texts:
            vector=[0.0]*self.dimensions
            for token in text.lower().split():
                index=int(hashlib.sha256(token.encode()).hexdigest()[:8],16)%self.dimensions
                vector[index]+=1.0
            norm=math.sqrt(sum(x*x for x in vector)) or 1.0
            vectors.append([x/norm for x in vector])
        return vectors

class NVIDIAEmbeddingProvider(EmbeddingProvider):
    """Optional NVIDIA NIM embedding endpoint using OpenAI-compatible embeddings."""
    def __init__(self, api_key: str, base_url: str, model: str):
        if not api_key or not model:
            raise ValueError("NVIDIA API key and embedding model ID are required")
        self.client=AsyncOpenAI(api_key=api_key,base_url=base_url)
        self.model=model
    async def embed(self,texts:list[str])->list[list[float]]:
        result=await self.client.embeddings.create(model=self.model,input=texts)
        return [item.embedding for item in result.data]
