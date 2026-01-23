"""
API security scanning
Integrates ffuf, kiterunner for endpoint discovery
"""

import logging
from typing import Dict, Any, List
from cm_engine.utils.tool_runner import ToolRunner
from cm_engine.utils.parsers import parse_json_output, parse_newline_output

logger = logging.getLogger(__name__)


class FfufWrapper:
    """Wrapper for ffuf fuzzing"""

    def __init__(self):
        self.runner = ToolRunner(timeout=300)

    def fuzz_endpoints(
        self, base_url: str, wordlist: str = None, extension: str = ""
    ) -> Dict[str, Any]:
        """
        Fuzz API endpoints
        
        Args:
            base_url: Base URL to fuzz
            wordlist: Wordlist file path
            extension: File extension to fuzz (.php, .txt, etc)
            
        Returns:
            Found endpoints
        """
        logger.info(f"Fuzzing endpoints for: {base_url}")

        if not self.runner.check_tool_installed("ffuf"):
            logger.warning(
                "ffuf not installed. Install from: https://github.com/ffuf/ffuf"
            )
            return {"error": "ffuf not installed"}

        cmd = ["ffuf", "-u", f"{base_url}/FUZZ{extension}", "-mc", "200,301,302,401,403"]
        
        if wordlist:
            cmd.extend(["-w", wordlist])
        else:
            # Use common wordlist locations
            cmd.extend(["-w", "/usr/share/wordlists/dirbuster/directory-list-2.3-small.txt"])

        result = self.runner.run("ffuf", cmd + ["-json"], capture_output=True)

        if result.success:
            data = parse_json_output(result.stdout, "ffuf")
            return {
                "base_url": base_url,
                "endpoints": data,
            }
        else:
            logger.error(f"ffuf failed: {result.stderr}")
            return {"error": result.stderr}


class KiterunnerWrapper:
    """Wrapper for kiterunner API discovery"""

    def __init__(self):
        self.runner = ToolRunner(timeout=300)

    def scan(self, target: str) -> Dict[str, Any]:
        """
        Scan for API endpoints using kiterunner
        
        Args:
            target: Target URL or IP
            
        Returns:
            Discovered API endpoints
        """
        logger.info(f"Scanning for API endpoints: {target}")

        if not self.runner.check_tool_installed("kr"):
            logger.warning(
                "kiterunner not installed. Install from: https://github.com/assetnote/kiterunner"
            )
            return {"error": "kiterunner not installed"}

        result = self.runner.run(
            "kiterunner",
            ["kr", "scan", target, "-o", "json"],
            capture_output=True,
        )

        if result.success:
            endpoints = parse_json_output(result.stdout, "kiterunner")
            return {
                "target": target,
                "endpoints": endpoints,
            }
        else:
            logger.error(f"kiterunner failed: {result.stderr}")
            return {"error": result.stderr}


class APIScanner:
    """Orchestrates API security scanning"""

    def __init__(self):
        self.ffuf = FfufWrapper()
        self.kiterunner = KiterunnerWrapper()

    def discover_endpoints(
        self, target: str, wordlist: str = None
    ) -> Dict[str, Any]:
        """
        Discover API endpoints
        
        Args:
            target: Target URL
            wordlist: Custom wordlist path
            
        Returns:
            Discovered endpoints
        """
        results = {"target": target}

        # Try kiterunner first (better for APIs)
        kr_result = self.kiterunner.scan(target)
        results["kiterunner"] = kr_result

        # Also try ffuf
        ffuf_result = self.ffuf.fuzz_endpoints(target, wordlist)
        results["ffuf"] = ffuf_result

        return results

    def test_common_vulns(self, endpoint: str, method: str = "GET") -> Dict[str, Any]:
        """
        Test for common API vulnerabilities
        
        Args:
            endpoint: API endpoint URL
            method: HTTP method
            
        Returns:
            Vulnerability test results
        """
        import httpx

        results = {
            "endpoint": endpoint,
            "method": method,
            "tests": [],
        }

        try:
            # Test 1: Missing authentication
            logger.info(f"Testing endpoint: {endpoint}")
            response = httpx.request(method, endpoint, follow_redirects=True)
            
            if response.status_code == 200:
                results["tests"].append(
                    {
                        "name": "Missing Authentication",
                        "vulnerable": True,
                        "description": f"Endpoint returned 200 without credentials",
                    }
                )

            # Test 2: IDOR - simple ID incrementation
            if "id=" in endpoint:
                idor_endpoint = endpoint.replace("id=1", "id=2")
                idor_response = httpx.request(method, idor_endpoint)
                if idor_response.status_code == 200:
                    results["tests"].append(
                        {
                            "name": "Insecure Direct Object Reference (IDOR)",
                            "vulnerable": True,
                            "description": "Different ID returned same status",
                        }
                    )

            # Test 3: SQL Injection
            sqli_payload = endpoint + "' OR '1'='1"
            sqli_response = httpx.request(method, sqli_payload)
            if sqli_response.status_code != response.status_code:
                results["tests"].append(
                    {
                        "name": "Potential SQL Injection",
                        "vulnerable": True,
                        "description": "Different response with SQLi payload",
                    }
                )

        except Exception as e:
            logger.error(f"Error testing endpoint: {e}")
            results["error"] = str(e)

        return results
