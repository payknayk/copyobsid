from pathlib import Path
from typing import Any, Optional
import httpx
from loguru import logger


class ObsidianClient:
    def __init__(self, vault_path: str, api_token: Optional[str] = None):
        self.vault_path = Path(vault_path)
        self.api_token = api_token
        self.api_url = "http://localhost:38473"
        logger.info(f"Obsidian client initialized for: {vault_path}")

    async def get_note(self, relative_path: str) -> Optional[dict[str, Any]]:
        full_path = self.vault_path / relative_path
        if not full_path.exists():
            logger.warning(f"Note not found: {relative_path}")
            return None
        try:
            content = full_path.read_text(encoding="utf-8")
            return {"path": relative_path, "content": content}
        except Exception as e:
            logger.error(f"Error reading note: {e}")
            return None

    async def create_note(
        self, relative_path: str, content: str, overwrite: bool = False
    ) -> bool:
        full_path = self.vault_path / relative_path
        if full_path.exists() and not overwrite:
            logger.warning(f"Note already exists: {relative_path}")
            return False
        try:
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8")
            logger.info(f"Note created: {relative_path}")
            return True
        except Exception as e:
            logger.error(f"Error creating note: {e}")
            return False

    async def update_note(self, relative_path: str, content: str) -> bool:
        return await self.create_note(relative_path, content, overwrite=True)

    async def delete_note(self, relative_path: str) -> bool:
        full_path = self.vault_path / relative_path
        try:
            if full_path.exists():
                full_path.unlink()
                logger.info(f"Note deleted: {relative_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting note: {e}")
            return False

    async def search(self, query: str) -> list[dict[str, Any]]:
        results = []
        for md_file in self.vault_path.rglob("*.md"):
            try:
                content = md_file.read_text(encoding="utf-8")
                if query.lower() in content.lower():
                    results.append(
                        {
                            "path": str(md_file.relative_to(self.vault_path)),
                            "preview": content[:200],
                        }
                    )
            except Exception:
                continue
        logger.debug(f"Search '{query}': {len(results)} results")
        return results

    async def get_graph(self) -> dict[str, Any]:
        links: dict[str, list[str]] = {}
        for md_file in self.vault_path.rglob("*.md"):
            try:
                content = md_file.read_text(encoding="utf-8")
                file_links = []
                for line in content.split("\n"):
                    if "[[" in line:
                        import re

                        matches = re.findall(r"\[\[(.+?)\]\]", line)
                        file_links.extend(matches)
                if file_links:
                    links[str(md_file.relative_to(self.vault_path))] = file_links
            except Exception:
                continue
        return {"nodes": list(links.keys()), "links": links}