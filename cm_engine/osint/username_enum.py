"""
Username enumeration using Sherlock and Maigret
"""

import logging
from typing import Dict, Any, List
from cm_engine.utils.tool_runner import ToolRunner
from cm_engine.utils.parsers import parse_json_output, parse_newline_output

logger = logging.getLogger(__name__)


class SherlockWrapper:
    """Wrapper for Sherlock username enumeration"""

    def __init__(self):
        self.runner = ToolRunner(timeout=300)

    def search(self, username: str) -> Dict[str, Any]:
        """
        Search for username across platforms
        
        Args:
            username: Username to search for
            
        Returns:
            Dict with results per platform
        """
        logger.info(f"Searching for username: {username}")

        # Check if sherlock is installed
        if not self.runner.check_tool_installed("sherlock"):
            logger.warning(
                "Sherlock not installed. Install with: pip install sherlock-project"
            )
            return {"error": "Sherlock not installed"}

        result = self.runner.run(
            "sherlock",
            ["sherlock", username, "--json", "--output", "-"],
            capture_output=True,
        )

        if result.success:
            found = parse_json_output(result.stdout, "sherlock")
            return {
                "username": username,
                "platforms_found": found,
                "total": len(found),
            }
        else:
            logger.error(f"Sherlock failed: {result.stderr}")
            return {"error": result.stderr, "username": username}


class MaigetWrapper:
    """Wrapper for Maigret username enumeration"""

    def __init__(self):
        self.runner = ToolRunner(timeout=300)

    def search(self, username: str) -> Dict[str, Any]:
        """Search using Maigret (newer, better maintained alternative)"""
        logger.info(f"Searching with Maigret: {username}")

        if not self.runner.check_tool_installed("maigret"):
            logger.warning(
                "Maigret not installed. Install with: pip install maigret"
            )
            return {"error": "Maigret not installed"}

        result = self.runner.run(
            "maigret",
            ["maigret", username, "--json"],
            capture_output=True,
        )

        if result.success:
            found = parse_json_output(result.stdout, "maigret")
            return {
                "username": username,
                "platforms_found": found,
                "total": len(found),
            }
        else:
            logger.error(f"Maigret failed: {result.stderr}")
            return {"error": result.stderr, "username": username}


class UsernameRecon:
    """Orchestrates username reconnaissance"""

    def __init__(self, prefer_maigret: bool = True):
        self.sherlock = SherlockWrapper()
        self.maigret = MaigetWrapper()
        self.prefer_maigret = prefer_maigret

    def search(self, username: str, use_both: bool = False) -> Dict[str, Any]:
        """
        Search for username using available tools
        
        Args:
            username: Username to search for
            use_both: Use both Sherlock and Maigret
            
        Returns:
            Combined results from all tools
        """
        results = {}

        if self.prefer_maigret:
            maigret_result = self.maigret.search(username)
            results["maigret"] = maigret_result

            if use_both:
                sherlock_result = self.sherlock.search(username)
                results["sherlock"] = sherlock_result
        else:
            sherlock_result = self.sherlock.search(username)
            results["sherlock"] = sherlock_result

            if use_both:
                maigret_result = self.maigret.search(username)
                results["maigret"] = maigret_result

        return {
            "username": username,
            "tools": results,
        }
