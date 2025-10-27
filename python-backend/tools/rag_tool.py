import aiohttp
import json
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from config import settings

class RagTool:
    def __init__(self, warehouse_id: str):
        self.warehouse_id = warehouse_id
        self.headers = {
            "Authorization": f"Token {settings.mem0_api_key}",
            "Content-Type": "application/json",
        }

    @kernel_function(
        description="Performs Retrieval-Augmented Generation to get relevant information.",
        name="perform_rag"
    )
    async def perform_rag(self, query: str) -> str:
        if not settings.enable_mem0 or not settings.mem0_api_key or not settings.mem0_endpoint:
            return "Mem0 RAG service is not configured."

        url = f"{settings.mem0_endpoint}/v1/memories/search"
        payload = {
            "query": query,
            "user_id": self.warehouse_id,  # Using warehouse_id as a unique identifier
        }

        async with aiohttp.ClientSession(headers=self.headers) as session:
            async with session.post(url, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    return json.dumps(data.get("results", []))
                else:
                    error_text = await response.text()
                    return f"Error with Mem0 RAG service: {response.status} - {error_text}"
