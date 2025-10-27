import aiohttp
import json
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from config import settings

class GiteeTool:
    def __init__(self, org_name: str, repo_name: str, branch: str):
        self.org_name = org_name
        self.repo_name = repo_name
        self.branch = branch

    @kernel_function(
        description="Searches for issues in the Gitee repository.",
        name="search_issues"
    )
    async def search_issues(self, query: str) -> str:
        if not settings.gitee_token:
            return "Gitee token is not configured."

        url = f"https://gitee.com/api/v5/search/issues?q={query}&repo={self.org_name}/{self.repo_name}&access_token={settings.gitee_token}"

        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return json.dumps(data)
                else:
                    return f"Error searching Gitee issues: {response.status}"
