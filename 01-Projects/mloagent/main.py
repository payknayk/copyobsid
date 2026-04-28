"""
MLO Agent - AI Agent for Obsidian automation
"""
import asyncio
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))

from loguru import logger
from core.agent import Agent
from integrations.ai_provider import create_provider


def load_config():
    # Load .env file
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
        logger.info(f"Loaded .env from {env_path}")

    vault_path = str(Path(__file__).parent.parent)

    provider_type = os.getenv("AI_PROVIDER", "mock")
    api_key = os.getenv("AI_API_KEY")
    model = os.getenv("AI_MODEL")
    base_url = os.getenv("OLLAMA_BASE_URL")
    
    provider_kwargs = {}
    if model:
        provider_kwargs["model"] = model
    if base_url:
        provider_kwargs["base_url"] = base_url
    
    ai_provider = create_provider(provider_type, api_key, **provider_kwargs)
    logger.info(f"AI Provider: {provider_type}" + (f" ({model})" if model else ""))

    config = {
        "vault_path": vault_path,
        "api_token": None,
        "ai_provider": ai_provider,
    }

    return config


async def main():
    logger.info("Starting MLO Agent...")

    config = load_config()
    agent = Agent(config)

    print("\n=== MLO Agent ===")
    print("Команды: создай заметку [имя], найди [запрос], спроси [вопрос], резюмируй [заметка]")
    print("Для выхода: Ctrl+C\n")

    while True:
        try:
            user_input = input("> ")
            if user_input.strip():
                response = await agent.process_message(user_input)
                print(f"\n{response}\n")
        except KeyboardInterrupt:
            break
        except EOFError:
            break

    await agent.stop()
    logger.info("MLO Agent stopped")


if __name__ == "__main__":
    asyncio.run(main())