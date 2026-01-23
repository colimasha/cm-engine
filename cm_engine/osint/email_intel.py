"""
Email intelligence gathering
Integrates holehe, h8mail, and theHarvester
"""

import logging
from typing import Dict, Any, List
from cm_engine.utils.tool_runner import ToolRunner
from cm_engine.utils.parsers import parse_json_output, parse_newline_output

logger = logging.getLogger(__name__)


class HoleheWrapper:
    """Wrapper for holehe email verification"""

    def __init__(self):
        self.runner = ToolRunner(timeout=120)

    def check(self, email: str) -> Dict[str, Any]:
        """
        Check email against 120+ platforms
        
        Args:
            email: Email address to check
            
        Returns:
            Platforms where email is registered
        """
        logger.info(f"Checking email with holehe: {email}")

        if not self.runner.check_tool_installed("holehe"):
            logger.warning("holehe not installed. Install with: pip install holehe")
            return {"error": "holehe not installed"}

        result = self.runner.run(
            "holehe",
            ["holehe", email, "--json"],
            capture_output=True,
        )

        if result.success:
            data = parse_json_output(result.stdout, "holehe")
            return {
                "email": email,
                "found_on": data,
                "total": len(data),
            }
        else:
            logger.error(f"holehe failed: {result.stderr}")
            return {"error": result.stderr, "email": email}


class H8mailWrapper:
    """Wrapper for h8mail breach data aggregation"""

    def __init__(self):
        self.runner = ToolRunner(timeout=120)

    def search(self, email: str) -> Dict[str, Any]:
        """
        Search email in breach databases
        
        Args:
            email: Email to search for
            
        Returns:
            Breach findings
        """
        logger.info(f"Searching breaches with h8mail: {email}")

        if not self.runner.check_tool_installed("h8mail"):
            logger.warning("h8mail not installed. Install with: pip install h8mail")
            return {"error": "h8mail not installed"}

        result = self.runner.run(
            "h8mail",
            ["h8mail", "-t", email, "-j"],
            capture_output=True,
        )

        if result.success:
            data = parse_json_output(result.stdout, "h8mail")
            return {
                "email": email,
                "breaches": data,
            }
        else:
            logger.error(f"h8mail failed: {result.stderr}")
            return {"error": result.stderr, "email": email}


class TheHarvesterWrapper:
    """Wrapper for theHarvester email gathering"""

    def __init__(self):
        self.runner = ToolRunner(timeout=120)

    def search(self, domain: str, sources: List[str] = None) -> Dict[str, Any]:
        """
        Gather emails from domain
        
        Args:
            domain: Domain to search
            sources: List of sources to use (default: all)
            
        Returns:
            Emails found
        """
        logger.info(f"Harvesting emails for: {domain}")

        if not self.runner.check_tool_installed("theHarvester"):
            logger.warning(
                "theHarvester not installed. Install from: https://github.com/laramies/theHarvester"
            )
            return {"error": "theHarvester not installed"}

        sources_arg = ",".join(sources) if sources else "all"
        result = self.runner.run(
            "theHarvester",
            ["theHarvester", "-d", domain, "-b", sources_arg, "-f", "-"],
            capture_output=True,
        )

        if result.success:
            emails = parse_newline_output(result.stdout)
            return {
                "domain": domain,
                "emails": emails,
                "total": len(emails),
            }
        else:
            logger.error(f"theHarvester failed: {result.stderr}")
            return {"error": result.stderr, "domain": domain}


class EmailRecon:
    """Orchestrates email reconnaissance"""

    def __init__(self):
        self.holehe = HoleheWrapper()
        self.h8mail = H8mailWrapper()
        self.harvester = TheHarvesterWrapper()

    def check_email(self, email: str, check_breaches: bool = True) -> Dict[str, Any]:
        """
        Comprehensive email check
        
        Args:
            email: Email to check
            check_breaches: Also search breach databases
            
        Returns:
            Platform registrations and breaches
        """
        results = {"email": email}

        # Check platform registrations
        holehe_result = self.holehe.check(email)
        results["platforms"] = holehe_result

        # Check breaches
        if check_breaches:
            breaches = self.h8mail.search(email)
            results["breaches"] = breaches

        return results

    def enumerate_domain_emails(self, domain: str) -> Dict[str, Any]:
        """
        Find emails for a domain
        
        Args:
            domain: Domain to enumerate
            
        Returns:
            List of emails found
        """
        return self.harvester.search(domain)
