from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from pipfeed_client import extract

VARIABLES = {
    "url": "url",
    "title": "title",
    "author": "author",
    "date": "date",
    "site_name": "siteName",
    "image": "topImage",
    "description": "description",
    "article_text": "text",
    "article_markdown": "markdown",
}


class ExtractArticleTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        article = extract(tool_parameters.get("url", ""), self.runtime.credentials.get("api_key", ""))
        for name, field in VARIABLES.items():
            yield self.create_variable_message(name, str(article.get(field) or ""))
        summary = article.get("summary")
        yield self.create_variable_message("summary", summary if isinstance(summary, list) else [])
        yield self.create_json_message({key: value for key, value in article.items() if key != "html"})
        yield self.create_text_message(article.get("markdown") or article.get("text") or "")
