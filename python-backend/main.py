import sys
sys.path.append('.')
import urllib.parse
import json
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import semantic_kernel as sk
from semantic_kernel.contents.chat_history import ChatHistory
from semantic_kernel.connectors.ai.open_ai import OpenAIChatPromptExecutionSettings
from semantic_kernel.functions.kernel_arguments import KernelArguments

from database.database import get_db
from database.models import Warehouse, Document
from schemas import ChatInput, MessageContentType
from kernel_factory import get_kernel
from config import settings
from tools.rag_tool import RagTool
from tools.github_tool import GithubTool
from tools.gitee_tool import GiteeTool

app = FastAPI(
    title="KoalaWiki Python Backend",
    description="An unofficial Python port of the KoalaWiki backend.",
    version="0.1.0",
)


@app.get("/")
async def read_root():
    return {"message": "Welcome to KoalaWiki Python Backend"}


async def stream_chat_responses(kernel: sk.Kernel, history: ChatHistory):
    chat_service = kernel.get_service("chat_completion")

    execution_settings = OpenAIChatPromptExecutionSettings(
        tool_call_behavior="auto_invoke_kernel_functions",
        max_tokens=2000,
        temperature=0.5,
    )

    is_reasoning = False
    is_message = False

    async for chunk in chat_service.get_streaming_chat_message_contents(
        history, execution_settings=execution_settings, kernel=kernel
    ):
        if not chunk:
            continue

        # Placeholder for reasoning content handling, as Python SK doesn't directly expose it yet.
        # We can simulate this or adjust based on future library updates.

        content = str(chunk)
        if content:
            if not is_message:
                is_message = True
                yield f"data: {json.dumps({'type': 'message_start'})}\n\n"

            message_data = {"type": "message_content", "content": content}
            yield f"data: {json.dumps(message_data)}\n\n"

    if is_message:
        yield f"data: {json.dumps({'type': 'message_end'})}\n\n"

    yield f"data: {json.dumps({'type': 'done'})}\n\n"


@app.post("/api/Responses")
async def api_responses(input_data: ChatInput, db: AsyncSession = Depends(get_db)):
    decoded_org_name = urllib.parse.unquote(input_data.organization_name)
    decoded_name = urllib.parse.unquote(input_data.name)

    warehouse_result = await db.execute(
        select(Warehouse).where(
            Warehouse.organization_name.ilike(decoded_org_name),
            Warehouse.name.ilike(decoded_name)
        )
    )
    warehouse = warehouse_result.scalars().first()
    if not warehouse:
        raise HTTPException(status_code=404, detail="Warehouse not found")

    document_result = await db.execute(
        select(Document).where(Document.warehouse_id == warehouse.id)
    )
    document = document_result.scalars().first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    chat_model = settings.deep_research_model if input_data.deep_research else settings.chat_model
    kernel = get_kernel(chat_model)

    if settings.enable_mem0:
        kernel.import_plugin(RagTool(warehouse.id), "RagTool")

    if "github.com" in warehouse.address:
        kernel.import_plugin(GithubTool(warehouse.organization_name, warehouse.name, warehouse.branch), "Github")
    elif "gitee.com" in warehouse.address and settings.gitee_token:
        kernel.import_plugin(GiteeTool(warehouse.organization_name, warehouse.name, warehouse.branch), "Gitee")

    history = ChatHistory()

    system_prompt = f"""
    You are an intelligent assistant for the {warehouse.name} repository.
    Repository URL: {warehouse.address}
    Branch: {warehouse.branch}
    """
    history.add_system_message(system_prompt)

    for msg in input_data.messages:
        role = msg.role.lower()
        if not msg.content:
            continue

        # Simplified handling for text content only for now
        text_content = ""
        for content_part in msg.content:
            if content_part.type == MessageContentType.TEXT:
                text_content += content_part.content + "\n"

        if text_content:
            if role == "user":
                history.add_user_message(text_content.strip())
            elif role == "assistant":
                history.add_assistant_message(text_content.strip())

    return StreamingResponse(
        stream_chat_responses(kernel, history),
        media_type="text/event-stream"
    )
