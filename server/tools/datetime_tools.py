"""Date and time tools for the MCP server."""

from datetime import datetime, timezone, timedelta
from fastmcp import FastMCP


def register_datetime_tools(mcp: FastMCP):
    """Register datetime tools with the MCP server."""

    @mcp.tool()
    def current_time(timezone_offset: int = 0) -> dict:
        """Get the current date and time. Optionally provide a UTC offset in hours."""
        tz = timezone(timedelta(hours=timezone_offset))
        now = datetime.now(tz)
        return {
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "day_of_week": now.strftime("%A"),
            "timezone_offset_hours": timezone_offset,
        }

    @mcp.tool()
    def days_between(date1: str, date2: str) -> int:
        """Calculate the number of days between two dates (format: YYYY-MM-DD)."""
        d1 = datetime.strptime(date1, "%Y-%m-%d")
        d2 = datetime.strptime(date2, "%Y-%m-%d")
        return abs((d2 - d1).days)

    @mcp.tool()
    def add_days(date: str, days: int) -> str:
        """Add (or subtract) days from a date. Returns the new date in YYYY-MM-DD format."""
        d = datetime.strptime(date, "%Y-%m-%d")
        result = d + timedelta(days=days)
        return result.strftime("%Y-%m-%d")

    @mcp.tool()
    def is_leap_year(year: int) -> bool:
        """Check if a year is a leap year."""
        return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)

    @mcp.tool()
    def timestamp_to_datetime(timestamp: float) -> str:
        """Convert a Unix timestamp to a human-readable datetime string (UTC)."""
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        return dt.isoformat()

    @mcp.tool()
    def datetime_to_timestamp(date_string: str) -> float:
        """Convert a datetime string (ISO format) to a Unix timestamp."""
        dt = datetime.fromisoformat(date_string)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
