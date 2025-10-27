import semantic_kernel as sk
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion
from config import settings

def get_kernel(chat_model: str) -> sk.Kernel:
    kernel = sk.Kernel()

    # Configure the OpenAI chat completion service
    kernel.add_chat_service(
        "chat_completion",
        OpenAIChatCompletion(
            ai_model_id=chat_model,
            api_key=settings.openai_api_key,
            endpoint=settings.openai_endpoint,
        ),
    )

    return kernel
