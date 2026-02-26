import requests
import json
import httpx
import asyncio
from typing import List, Dict

class LLM:

    def __init__(self):
        self.url = "http://localhost:8081"

    async def chat_completion(self, 
        messages: List[Dict[str, str]], 
        max_tokens: int = 1024,
        temperature: float = 0.7):
        payload = {
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(self.url, json=payload)
        return response



    