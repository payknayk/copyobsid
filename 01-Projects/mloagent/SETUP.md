# Настройка AI провайдеров

## Переменные окружения

Создай файл `.env` в папке `01-Projects/mloagent/`:

### OpenAI (GPT-4)
```bash
AI_PROVIDER=openai
AI_API_KEY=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
```

### Anthropic Claude
```bash
AI_PROVIDER=claude
AI_API_KEY=sk-ant-...
```

### Ollama (локально, бесплатно)
```bash
AI_PROVIDER=ollama
# Модель: llama3, mistral, codellama, mistral
AI_MODEL=llama3
```
**Установи**: https://ollama.com/download

### OpenRouter (бесплатно)
```bash
AI_PROVIDER=openrouter
# Ключ не обязателен для бесплатных моделей
AI_MODEL=google/gemini-flash-1.5-8b
```
**Регистрация**: https://openrouter.ai/

### Mock (тестовый)
```bash
AI_PROVIDER=mock
```

## Популярные бесплатные модели

| Провайдер | Модель | Лимиты |
|-----------|--------|--------|
| Ollama | llama3 | Безлимитно |
| Ollama | mistral | Безлимитно |
| OpenRouter | google/gemini-flash-1.5-8b | 1000/день |
| OpenRouter | meta-llama-3.1-8b-instruct | 1000/день |

## Запуск

```bash
cd 01-Projects/mloagent
python main.py
```

## Команды

| Команда | Описание |
|---------|----------|
| `создай заметку [имя]` | Создать заметку |
| `найди [запрос]` | Поиск |
| `прочитай [заметка]` | Прочитать |
| `спроси [вопрос]` | AI вопрос |
| `резюмируй [заметка]` | Резюме текста |
| `извлеки задачи [заметка]` | Извлечь задачи |
| `добавь задачу [текст]` | В Inbox |