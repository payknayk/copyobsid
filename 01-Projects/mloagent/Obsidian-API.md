# Интеграция с Obsidian API

## Методы API

### Подключение
- Vault path — путь к хранилищу
- Token — API токен Obsidian

### Операции

| Метод | Описание |
|-------|----------|
| `get_note(path)` | Получить содержимое заметки |
| `create_note(path, content)` | Создать заметку |
| `update_note(path, content)` | Обновить заметку |
| `delete_note(path)` | Удалить заметку |
| `search(query)` | Поиск по заметкам |
| `get_graph()` | Получить граф связей |

## Интеграция с Copilot

- Отправка промптов через custom prompts
- Получение ответов
- Логирование диалогов

## Пример использования

```python
from obsidian import ObsidianClient

client = ObsidianClient(vault_path, token)
note = client.get_note("01-Projects/mloagent/Проект-mloagent.md")
```