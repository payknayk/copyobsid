from typing import Any, Optional
from loguru import logger


class MessageHandler:
    def __init__(self, config: dict[str, Any]):
        self.config = config
        self.obsidian_client = None
        self.ai_provider = None

        if "vault_path" in config:
            from integrations.obsidian import ObsidianClient
            self.obsidian_client = ObsidianClient(
                vault_path=config["vault_path"],
                api_token=config.get("api_token")
            )

        if config.get("ai_provider"):
            self.ai_provider = config["ai_provider"]

        self.handlers = {
            "obsidian": self._handle_obsidian,
            "ai": self._handle_ai,
            "task": self._handle_task,
            "default": self._handle_default,
        }

    async def handle(
        self, message: str, route: str, context: Optional[dict] = None
    ) -> str:
        handler = self.handlers.get(route, self.handlers["default"])
        return await handler(message, context or {})

    async def _handle_obsidian(self, message: str, context: dict) -> str:
        msg_lower = message.lower()
        
        if "создай" in msg_lower or "create" in msg_lower:
            return await self._create_note(message)
        elif "найди" in msg_lower or "search" in msg_lower:
            return await self._search_notes(message)
        elif "прочитай" in msg_lower or "read" in msg_lower:
            return await self._read_note(message)
        
        logger.info(f"Obsidian action: {message}")
        return "Используй: 'создай заметку [название]', 'найди [запрос]', 'прочитай [название]'"

    async def _create_note(self, message: str) -> str:
        import re
        match = re.search(r"(?:создай заметку|create note)\s+(.+)", message.lower())
        if match:
            title = match.group(1).strip()
            path = f"01-Projects/mloagent/{title}.md"
            content = f"# {title}\n\nСоздано через MLO Agent"
            
            if self.obsidian_client:
                success = await self.obsidian_client.create_note(path, content)
                if success:
                    return f"Заметка создана: {path}"
            return f"Создал: {title}"
        return "Укажи название заметки"

    async def _search_notes(self, message: str) -> str:
        import re
        match = re.search(r"(?:найди|search)\s+(.+)", message.lower())
        if match:
            query = match.group(1).strip()
            if self.obsidian_client:
                results = await self.obsidian_client.search(query)
                if results:
                    return f"Найдено {len(results)}: {', '.join([r['path'] for r in results[:3]])}"
            return f"Нет результатов для: {query}"
        return "Укажи запрос для поиска"

    async def _read_note(self, message: str) -> str:
        import re
        match = re.search(r"(?:прочитай|read)\s+(.+)", message.lower())
        if match:
            path = match.group(1).strip()
            if self.obsidian_client:
                note = await self.obsidian_client.get_note(path)
                if note:
                    content = note["content"][:200]
                    return f"```\n{content}...\n```"
            return f"Заметка не найдена: {path}"
        return "Укажи название заметки"

    async def _handle_ai(self, message: str, context: dict) -> str:
        msg_lower = message.lower()
        
        if "резюмируй" in msg_lower or "summarize" in msg_lower:
            return await self._summarize(message)
        elif "извлеки" in msg_lower or "extract" in msg_lower:
            return await self._extract_tasks(message)
        
        if self.ai_provider:
            system_prompt = "Ты - AI ассистент для второго мозга Obsidian. Помогаешь анализировать, категоризировать и связывать заметки."
            return await self.ai_provider.chat(message, system_prompt)
        
        return "AI провайдер не настроен. Добавь api_key в config"

    async def _summarize(self, message: str) -> str:
        import re
        match = re.search(r"(?:резюмируй|summarize)\s+(.+)", message.lower())
        if match:
            path = match.group(1).strip()
            if self.obsidian_client:
                note = await self.obsidian_client.get_note(path)
                if note and self.ai_provider:
                    return await self.ai_provider.chat(
                        f"Создай краткое резюме этого текста:\n\n{note['content'][:2000]}",
                        "Ты - помощник для создания резюме. Отвечай кратко и по делу."
                    )
            return "Заметка не найдена или нет AI провайдера"
        return "Укажи заметку для резюмирования"

    async def _extract_tasks(self, message: str) -> str:
        import re
        match = re.search(r"(?:извлеки tasks|extract tasks)\s+(.+)", message.lower())
        if match:
            path = match.group(1).strip()
            if self.obsidian_client:
                note = await self.obsidian_client.get_note(path)
                if note and self.ai_provider:
                    return await self.ai_provider.chat(
                        f"Извлеки задачи из этого текста в формате чеклиста:\n\n{note['content'][:2000]}",
                        "Ты - помощник для извлечения задач. Выведи задачи в формате - [ ] задача"
                    )
            return "Заметка не найдена"
        return "Укажи заметку для извлечения задач"

    async def _handle_task(self, message: str, context: dict) -> str:
        msg_lower = message.lower()
        
        if "добавь задачу" in msg_lower or "add task" in msg_lower:
            return await self._add_task(message)
        
        logger.info(f"Task action: {message}")
        return "Используй: 'добавь задачу [текст]'"

    async def _add_task(self, message: str) -> str:
        import re
        match = re.search(r"(?:добавь задачу|add task)\s+(.+)", message.lower())
        if match:
            task = match.group(1).strip()
            path = "00-System/Inbox.md"
            content = f"\n- [ ] {task}"
            
            if self.obsidian_client:
                existing = await self.obsidian_client.get_note(path)
                new_content = (existing["content"] + content) if existing else f"# Inbox\n{content}"
                await self.obsidian_client.update_note(path, new_content)
                return f"Задача добавлена: {task}"
            return f"Задача: {task}"
        return "Укажи текст задачи"

    async def _handle_default(self, message: str, context: dict) -> str:
        return """Доступные команды:
- 'создай заметку [название]' - создать заметку
- 'найди [запрос]' - поиск
- 'прочитай [название]' - прочитать
- 'спроси [вопрос]' - AI вопрос
- 'резюмируй [заметка]' - создать резюме
- 'извлеки задачи [заметка]' - извлечь задачи
- 'добавь задачу [текст]' - добавить в Inbox"""