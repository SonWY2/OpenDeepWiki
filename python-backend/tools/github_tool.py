import aiohttp
import json
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from config import settings

class GithubTool:
    def __init__(self, org_name: str, repo_name: str, branch: str):
        self.org_name = org_name
        self.repo_name = repo_name
        self.branch = branch
        self.base_url = f"https://api.github.com/repos/{org_name}/{repo_name}"
        self.headers = {
            "Authorization": f"token {settings.github_token}",
            "Accept": "application/vnd.github.v3+json",
        }

    @kernel_function(
        description="Searches for issues in the GitHub repository.",
        name="search_issues"
    )
    async def search_issues(self, query: str) -> str:
        if not settings.github_token:
            return "GitHub token is not configured."

        url = f"https://api.github.com/search/issues?q={query}+repo:{self.org_name}/{self.repo_name}"

        async with aiohttp.ClientSession(headers=self.headers) as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return json.dumps(data.get("items", []))
                else:
                    return f"Error searching GitHub issues: {response.status}"
