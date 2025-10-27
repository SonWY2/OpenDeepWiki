from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str
    openai_endpoint: str = "https://api.openai.com/v1"
    chat_model: str = "gpt-4"
    deep_research_model: str = "gpt-4-turbo"
    database_url: str
    enable_mem0: bool = False
    mem0_api_key: str = ""
    mem0_endpoint: str = ""
    github_token: str = ""
    gitee_token: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
