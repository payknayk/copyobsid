"""
Test script for Obsidian integration
"""
import asyncio
import sys
from pathlib import Path

# Add the current directory to the path so we can import from integrations
sys.path.insert(0, str(Path(__file__).parent))

from integrations.obsidian.client import ObsidianClient

async def test_obsidian():
    # The vault path is two levels up from this script (since we are in 01-Projects/mloagent)
    # The vault root is the parent of the mloagent folder, which is the parent of 01-Projects
    # So: script_dir = 01-Projects/mloagent
    #     parent of script_dir = 01-Projects
    #     parent of that = mlo26 (which is the vault root)
    vault_path = Path(__file__).parent.parent.parent  # This should be the root of the vault
    print(f"Vault path: {vault_path}")
    
    # Initialize the Obsidian client
    client = ObsidianClient(vault_path=str(vault_path))
    
    # Define a test note path and content
    test_note_path = "01-Projects/mloagent/test_obsidian_integration.md"
    test_content = """# Test Note

This is a test note created by the MLO Agent to verify Obsidian integration.

## Created at
{{date}}

## Content
- This is a test
- To verify the integration works
"""
    
    # Create the note
    print(f"Creating note: {test_note_path}")
    create_result = await client.create_note(test_note_path, test_content)
    print(f"Create result: {create_result}")
    
    # Read the note back
    print(f"Reading note: {test_note_path}")
    note = await client.get_note(test_note_path)
    if note:
        print(f"Note content (first 500 chars):\\n{note['content'][:500]}")
    else:
        print("Note not found!")
    
    # Optionally, delete the note after testing
    # delete_result = await client.delete_note(test_note_path)
    # print(f"Delete result: {delete_result}")

if __name__ == "__main__":
    asyncio.run(test_obsidian())