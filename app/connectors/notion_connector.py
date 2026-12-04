import json
from pathlib import Path
from typing import Any
from app.connectors.base import BaseConnector


class NotionConnector(BaseConnector):
    def __init__(self, mock_path: str = "data/mock_data/notion.json"):
        self.mock_path = Path(mock_path)

    def fetch_documents(self) -> list[dict[str, Any]]:
        with open(self.mock_path, "r", encoding="utf-8") as f:
            return json.load(f)