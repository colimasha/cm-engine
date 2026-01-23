"""
JWT vulnerability scanning
Integrates jwt_tool for token analysis
"""

import logging
import base64
import json
from typing import Dict, Any
from cm_engine.utils.tool_runner import ToolRunner
from cm_engine.utils.parsers import parse_json_output

logger = logging.getLogger(__name__)


class JWTScanner:
    """JWT vulnerability scanner using jwt_tool"""

    def __init__(self):
        self.runner = ToolRunner(timeout=120)

    def analyze_token(self, token: str) -> Dict[str, Any]:
        """
        Analyze JWT token structure and vulnerabilities
        
        Args:
            token: JWT token to analyze
            
        Returns:
            Analysis results including vulnerabilities
        """
        logger.info("Analyzing JWT token")

        # First, parse the token manually to get structure
        analysis = {"token": token[:50] + "..."}

        try:
            # JWT structure: header.payload.signature
            parts = token.split(".")
            if len(parts) != 3:
                return {"error": "Invalid JWT format"}

            analysis["parts_count"] = 3

            # Decode header
            header = json.loads(base64.urlsafe_b64decode(parts[0] + "=="))
            analysis["header"] = header

            # Decode payload
            payload = json.loads(base64.urlsafe_b64decode(parts[1] + "=="))
            analysis["payload"] = payload

            # Check for common vulnerabilities
            analysis["vulnerabilities"] = self._check_vulnerabilities(header, payload)

        except Exception as e:
            logger.error(f"Error decoding JWT: {e}")
            return {"error": f"Failed to decode JWT: {e}"}

        # Try to use jwt_tool if available
        if self.runner.check_tool_installed("jwt_tool.py"):
            result = self.runner.run(
                "jwt_tool",
                ["jwt_tool.py", token, "-M", "at"],
                capture_output=True,
            )
            if result.success:
                try:
                    analysis["jwt_tool_results"] = parse_json_output(
                        result.stdout, "jwt_tool"
                    )
                except:
                    analysis["jwt_tool_output"] = result.stdout

        return analysis

    def _check_vulnerabilities(self, header: Dict, payload: Dict) -> list:
        """Check for common JWT vulnerabilities"""
        vulns = []

        # Check for 'none' algorithm
        if header.get("alg") == "none":
            vulns.append(
                {
                    "type": "CRITICAL",
                    "vulnerability": "Algorithm set to 'none'",
                    "description": "Token signature verification disabled",
                    "remediation": "Enforce strong algorithms (RS256, HS256)",
                }
            )

        # Check for symmetric algorithm in keys that should be asymmetric
        if header.get("alg") in ["HS256", "HS384", "HS512"]:
            vulns.append(
                {
                    "type": "HIGH",
                    "vulnerability": "Symmetric algorithm used",
                    "description": "HS algorithms use shared secret - asymmetric is preferred",
                    "remediation": "Use RS256, ES256, or other asymmetric algorithms",
                }
            )

        # Check expiration
        if "exp" not in payload:
            vulns.append(
                {
                    "type": "MEDIUM",
                    "vulnerability": "Missing expiration (exp) claim",
                    "description": "Token does not expire",
                    "remediation": "Add exp claim with short lifetime",
                }
            )

        # Check for empty claims
        if len(payload) <= 2:  # Usually just iat and sub
            vulns.append(
                {
                    "type": "LOW",
                    "vulnerability": "Minimal claims in payload",
                    "description": "Token may lack necessary authorization info",
                    "remediation": "Include role/permission claims",
                }
            )

        return vulns

    def test_secret(self, token: str, wordlist_path: str = None) -> Dict[str, Any]:
        """
        Try to brute-force JWT secret
        
        Args:
            token: JWT token
            wordlist_path: Path to wordlist for brute-forcing
            
        Returns:
            Secret if found, or indication it's not weak
        """
        logger.info("Attempting to brute-force JWT secret")

        if not self.runner.check_tool_installed("jwt_tool.py"):
            logger.warning(
                "jwt_tool not installed. Install from: https://github.com/ticarpi/jwt_tool"
            )
            return {"error": "jwt_tool not installed"}

        # jwt_tool brute-force capability
        cmd = ["jwt_tool.py", token, "-M", "at"]
        if wordlist_path:
            cmd.extend(["-wl", wordlist_path])

        result = self.runner.run("jwt_tool", cmd, capture_output=True)

        if result.success:
            if "Secret" in result.stdout or "secret" in result.stdout:
                return {
                    "cracked": True,
                    "output": result.stdout,
                }
            else:
                return {
                    "cracked": False,
                    "message": "Secret not found in common wordlists",
                }
        else:
            logger.error(f"jwt_tool failed: {result.stderr}")
            return {"error": result.stderr}
