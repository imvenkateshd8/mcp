"""Calculator tools for the MCP server."""

import math
from fastmcp import FastMCP


def register_calculator_tools(mcp: FastMCP):
    """Register calculator tools with the MCP server."""

    @mcp.tool()
    def add(a: float, b: float) -> float:
        """Add two numbers together."""
        return a + b

    @mcp.tool()
    def subtract(a: float, b: float) -> float:
        """Subtract b from a."""
        return a - b

    @mcp.tool()
    def multiply(a: float, b: float) -> float:
        """Multiply two numbers."""
        return a * b

    @mcp.tool()
    def divide(a: float, b: float) -> float:
        """Divide a by b. Returns an error message if b is zero."""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b

    @mcp.tool()
    def power(base: float, exponent: float) -> float:
        """Raise base to the power of exponent."""
        return math.pow(base, exponent)

    @mcp.tool()
    def sqrt(number: float) -> float:
        """Calculate the square root of a number."""
        if number < 0:
            raise ValueError("Cannot calculate square root of a negative number")
        return math.sqrt(number)
