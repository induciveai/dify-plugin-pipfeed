from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from pipfeed_client import PipFeedError, extract

CHECK_URL = "https://github.blog/news-insights/octoverse/octoverse-2024/"


class PipFeedProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            extract(CHECK_URL, credentials.get("api_key", ""))
        except PipFeedError as error:
            raise ToolProviderCredentialValidationError(str(error)) from error
