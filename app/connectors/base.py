from abc import ABC, abstractmethod
from typing import Any


class BaseConnector(ABC):
    @abstractmethod
    def fetch_documents(self) -> list[dict[str, Any]]:
        """Return a list of raw document dictionaries."""
        pass