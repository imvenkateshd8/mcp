"""Text processing tools for the MCP server."""

import re
import hashlib
from fastmcp import FastMCP


def register_text_tools(mcp: FastMCP):
    """Register text tools with the MCP server."""

    @mcp.tool()
    def word_count(text: str) -> dict:
        """Count words, characters, sentences, and paragraphs in text."""
        words = len(text.split())
        characters = len(text)
        characters_no_spaces = len(text.replace(" ", ""))
        sentences = len(re.split(r'[.!?]+', text.strip())) - (1 if text.strip()[-1:] in '.!?' else 0) if text.strip() else 0
        paragraphs = len([p for p in text.split('\n\n') if p.strip()])
        return {
            "words": words,
            "characters": characters,
            "characters_no_spaces": characters_no_spaces,
            "sentences": max(sentences, 0),
            "paragraphs": max(paragraphs, 1) if text.strip() else 0,
        }

    @mcp.tool()
    def reverse_text(text: str) -> str:
        """Reverse the given text."""
        return text[::-1]

    @mcp.tool()
    def to_uppercase(text: str) -> str:
        """Convert text to uppercase."""
        return text.upper()

    @mcp.tool()
    def to_lowercase(text: str) -> str:
        """Convert text to lowercase."""
        return text.lower()

    @mcp.tool()
    def hash_text(text: str, algorithm: str = "sha256") -> str:
        """Hash text using the specified algorithm (md5, sha1, sha256, sha512)."""
        algorithm = algorithm.lower()
        if algorithm not in ("md5", "sha1", "sha256", "sha512"):
            raise ValueError(f"Unsupported algorithm: {algorithm}. Use md5, sha1, sha256, or sha512.")
        hasher = hashlib.new(algorithm)
        hasher.update(text.encode("utf-8"))
        return hasher.hexdigest()

    @mcp.tool()
    def extract_emails(text: str) -> list[str]:
        """Extract all email addresses from the given text."""
        pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        return re.findall(pattern, text)

    @mcp.tool()
    def extract_urls(text: str) -> list[str]:
        """Extract all URLs from the given text."""
        pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        return re.findall(pattern, text)
