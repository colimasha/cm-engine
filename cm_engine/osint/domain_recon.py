"""
Domain and subdomain reconnaissance
Integrates Subfinder, Amass, dnsx, httpx
"""

import logging
from typing import Dict, Any, List
from cm_engine.utils.tool_runner import ToolRunner
from cm_engine.utils.parsers import parse_json_output, parse_newline_output

logger = logging.getLogger(__name__)


class SubfinderWrapper:
    """Wrapper for Subfinder subdomain discovery"""

    def __init__(self):
        self.runner = ToolRunner(timeout=120)

    def enumerate(self, domain: str) -> Dict[str, Any]:
        """
        Find subdomains using Subfinder
        
        Args:
            domain: Domain to enumerate
            
        Returns:
            List of subdomains
        """
        logger.info(f"Enumerating subdomains with Subfinder: {domain}")

        if not self.runner.check_tool_installed("subfinder"):
            logger.warning(
                "Subfinder not installed. Install from: https://github.com/projectdiscovery/subfinder"
            )
            return {"error": "Subfinder not installed"}

        result = self.runner.run(
            "subfinder",
            ["subfinder", "-d", domain, "-json"],
            capture_output=True,
        )

        if result.success:
            subdomains = parse_json_output(result.stdout, "subfinder")
            return {
                "domain": domain,
                "subdomains": subdomains,
                "total": len(subdomains) if isinstance(subdomains, list) else 0,
            }
        else:
            logger.error(f"Subfinder failed: {result.stderr}")
            return {"error": result.stderr, "domain": domain}


class AmassWrapper:
    """Wrapper for OWASP Amass subdomain enumeration"""

    def __init__(self):
        self.runner = ToolRunner(timeout=600)

    def enumerate(self, domain: str, active: bool = False) -> Dict[str, Any]:
        """
        Find subdomains using Amass
        
        Args:
            domain: Domain to enumerate
            active: Use active enumeration
            
        Returns:
            List of subdomains
        """
        logger.info(f"Enumerating subdomains with Amass: {domain}")

        if not self.runner.check_tool_installed("amass"):
            logger.warning(
                "Amass not installed. Install from: https://github.com/owasp-amass/amass"
            )
            return {"error": "Amass not installed"}

        cmd = ["amass", "enum", "-d", domain, "-json"]
        if active:
            cmd.append("-active")

        result = self.runner.run("amass", cmd, capture_output=True)

        if result.success:
            subdomains = parse_json_output(result.stdout, "amass")
            return {
                "domain": domain,
                "subdomains": subdomains,
                "total": len(subdomains) if isinstance(subdomains, list) else 0,
            }
        else:
            logger.error(f"Amass failed: {result.stderr}")
            return {"error": result.stderr, "domain": domain}


class HttpxWrapper:
    """Wrapper for httpx to probe live hosts"""

    def __init__(self):
        self.runner = ToolRunner(timeout=120)

    def probe(self, hosts: List[str]) -> Dict[str, Any]:
        """
        Probe hosts to check if live
        
        Args:
            hosts: List of hosts/subdomains
            
        Returns:
            Live hosts with status codes
        """
        logger.info(f"Probing {len(hosts)} hosts with httpx")

        if not self.runner.check_tool_installed("httpx"):
            logger.warning(
                "httpx not installed. Install from: https://github.com/projectdiscovery/httpx"
            )
            return {"error": "httpx not installed"}

        # Write hosts to temp file since httpx reads from stdin
        import tempfile
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("\n".join(hosts))
            temp_file = f.name

        result = self.runner.run(
            "httpx",
            ["httpx", "-l", temp_file, "-json"],
            capture_output=True,
        )

        if result.success:
            live_hosts = parse_json_output(result.stdout, "httpx")
            return {
                "total_probed": len(hosts),
                "live_hosts": live_hosts,
                "total_live": len(live_hosts) if isinstance(live_hosts, list) else 0,
            }
        else:
            logger.error(f"httpx failed: {result.stderr}")
            return {"error": result.stderr}


class DnsxWrapper:
    """Wrapper for dnsx DNS toolkit"""

    def __init__(self):
        self.runner = ToolRunner(timeout=120)

    def resolve(self, hosts: List[str]) -> Dict[str, Any]:
        """
        Resolve DNS records for hosts
        
        Args:
            hosts: List of hosts to resolve
            
        Returns:
            DNS records
        """
        logger.info(f"Resolving DNS for {len(hosts)} hosts")

        if not self.runner.check_tool_installed("dnsx"):
            logger.warning(
                "dnsx not installed. Install from: https://github.com/projectdiscovery/dnsx"
            )
            return {"error": "dnsx not installed"}

        import tempfile
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("\n".join(hosts))
            temp_file = f.name

        result = self.runner.run(
            "dnsx",
            ["dnsx", "-l", temp_file, "-json", "-resp"],
            capture_output=True,
        )

        if result.success:
            dns_records = parse_json_output(result.stdout, "dnsx")
            return {
                "hosts": dns_records,
                "total": len(dns_records) if isinstance(dns_records, list) else 0,
            }
        else:
            logger.error(f"dnsx failed: {result.stderr}")
            return {"error": result.stderr}


class DomainRecon:
    """Orchestrates domain reconnaissance workflow"""

    def __init__(self, prefer_subfinder: bool = True):
        self.subfinder = SubfinderWrapper()
        self.amass = AmassWrapper()
        self.httpx = HttpxWrapper()
        self.dnsx = DnsxWrapper()
        self.prefer_subfinder = prefer_subfinder

    def enumerate_subdomains(
        self, domain: str, use_both: bool = False
    ) -> Dict[str, Any]:
        """
        Find all subdomains for a domain
        
        Args:
            domain: Domain to enumerate
            use_both: Use both Subfinder and Amass
            
        Returns:
            List of subdomains from all sources
        """
        results = {"domain": domain}

        if self.prefer_subfinder:
            sf_result = self.subfinder.enumerate(domain)
            results["subfinder"] = sf_result

            if use_both:
                amass_result = self.amass.enumerate(domain)
                results["amass"] = amass_result
        else:
            amass_result = self.amass.enumerate(domain)
            results["amass"] = amass_result

            if use_both:
                sf_result = self.subfinder.enumerate(domain)
                results["subfinder"] = sf_result

        return results

    def full_recon(self, domain: str) -> Dict[str, Any]:
        """
        Complete domain reconnaissance workflow
        
        Args:
            domain: Domain to investigate
            
        Returns:
            Subdomains, live hosts, and DNS records
        """
        logger.info(f"Starting full domain reconnaissance for: {domain}")

        # 1. Enumerate subdomains
        subdomains_result = self.enumerate_subdomains(domain)

        # Extract subdomain list for next steps
        all_subs = []
        for tool in ["subfinder", "amass"]:
            if tool in subdomains_result:
                subs = subdomains_result[tool].get("subdomains", [])
                if isinstance(subs, list):
                    all_subs.extend(subs)

        all_subs = list(set(all_subs))  # Deduplicate
        logger.info(f"Found {len(all_subs)} unique subdomains")

        # 2. Probe for live hosts
        httpx_result = self.httpx.probe(all_subs)

        # 3. Resolve DNS
        dnsx_result = self.dnsx.resolve(all_subs)

        return {
            "domain": domain,
            "subdomains": subdomains_result,
            "live_hosts": httpx_result,
            "dns_records": dnsx_result,
        }
