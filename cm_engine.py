"""
CM-Engine - Advanced Web Vulnerability Scanner
Core implementation with modular architecture
"""

import asyncio
import aiohttp
import argparse
import json
import sqlite3
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import re
from urllib.parse import urlparse, parse_qs, urlencode
import hashlib


# ==================== CORE MODELS ====================

class Severity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Finding:
    module: str
    vulnerability: str
    severity: Severity
    url: str
    evidence: str
    remediation: str
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


# ==================== REQUEST HANDLER ====================

class Requester:
    def __init__(self, rate_limit: int = 10, proxy: Optional[str] = None, 
                 auth: Optional[str] = None):
        self.rate_limit = rate_limit
        self.proxy = proxy
        self.auth = auth
        self.session = None
        self._request_times = []
        
    async def __aenter__(self):
        headers = {"User-Agent": "CM-Engine/1.0"}
        if self.auth:
            if self.auth.startswith("Bearer "):
                headers["Authorization"] = self.auth
            elif ":" in self.auth:
                # Basic auth
                import base64
                encoded = base64.b64encode(self.auth.encode()).decode()
                headers["Authorization"] = f"Basic {encoded}"
        
        connector = aiohttp.TCPConnector(ssl=False)
        self.session = aiohttp.ClientSession(
            headers=headers,
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=10)
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def _rate_limit_check(self):
        """Implement rate limiting"""
        now = time.time()
        self._request_times = [t for t in self._request_times if now - t < 1.0]
        
        if len(self._request_times) >= self.rate_limit:
            sleep_time = 1.0 - (now - self._request_times[0])
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
        
        self._request_times.append(time.time())
    
    async def request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request with rate limiting"""
        await self._rate_limit_check()
        
        try:
            async with self.session.request(method, url, **kwargs) as response:
                text = await response.text()
                return {
                    "status": response.status,
                    "headers": dict(response.headers),
                    "body": text,
                    "url": str(response.url)
                }
        except Exception as e:
            return {
                "status": 0,
                "headers": {},
                "body": "",
                "error": str(e)
            }


# ==================== PARAMETER POLLUTION MODULE ====================

class ParameterPollutionScanner:
    def __init__(self, requester: Requester):
        self.requester = requester
        self.findings = []
    
    async def scan(self, url: str) -> List[Finding]:
        """Detect HTTP Parameter Pollution vulnerabilities"""
        findings = []
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        
        if not params:
            return findings
        
        for param_name in params.keys():
            # Test parameter duplication
            test_url = await self._test_pollution(url, param_name)
            if test_url:
                findings.append(Finding(
                    module="param_pollution",
                    vulnerability="HTTP Parameter Pollution",
                    severity=Severity.MEDIUM,
                    url=url,
                    evidence=f"Parameter '{param_name}' vulnerable to pollution",
                    remediation="Implement strict parameter parsing and validation"
                ))
        
        return findings
    
    async def _test_pollution(self, url: str, param: str) -> bool:
        """Test if parameter accepts pollution"""
        parsed = urlparse(url)
        base_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        
        # Test with duplicate parameters
        test_params = f"{parsed.query}&{param}=polluted_value"
        test_url = f"{base_url}?{test_params}"
        
        response = await self.requester.request("GET", test_url)
        
        # Check if both values are processed
        if response["status"] == 200:
            body = response["body"].lower()
            return "polluted_value" in body
        
        return False


# ==================== CACHE POISONING MODULE ====================

class CachePoisoningScanner:
    def __init__(self, requester: Requester):
        self.requester = requester
    
    async def scan(self, url: str) -> List[Finding]:
        """Detect cache poisoning vulnerabilities"""
        findings = []
        
        # Check if endpoint is cacheable
        cacheable, cache_headers = await self._check_cacheable(url)
        
        if not cacheable:
            return findings
        
        # Test unkeyed inputs
        test_headers = {
            "X-Forwarded-Host": "evil.com",
            "X-Original-URL": "/admin",
            "X-Rewrite-URL": "/admin"
        }
        
        for header, value in test_headers.items():
            response = await self.requester.request(
                "GET", url, headers={header: value}
            )
            
            if value in response.get("body", ""):
                findings.append(Finding(
                    module="cache_poisoning",
                    vulnerability="Web Cache Poisoning",
                    severity=Severity.HIGH,
                    url=url,
                    evidence=f"Unkeyed header '{header}' reflected in response",
                    remediation="Ensure all user-controllable inputs are part of cache key"
                ))
        
        return findings
    
    async def _check_cacheable(self, url: str) -> tuple:
        """Check if endpoint is cacheable"""
        response = await self.requester.request("GET", url)
        headers = response.get("headers", {})
        
        cache_indicators = [
            "cache-control",
            "age",
            "x-cache",
            "cf-cache-status"
        ]
        
        cache_headers = {k: v for k, v in headers.items() 
                        if k.lower() in cache_indicators}
        
        is_cacheable = bool(cache_headers) and \
                      "no-store" not in headers.get("cache-control", "").lower()
        
        return is_cacheable, cache_headers


# ==================== SSRF DETECTION MODULE ====================

class SSRFScanner:
    def __init__(self, requester: Requester):
        self.requester = requester
        self.callback_domain = "burpcollaborator.net"  # Replace with your callback
    
    async def scan(self, url: str) -> List[Finding]:
        """Advanced SSRF detection"""
        findings = []
        
        # Find potential SSRF parameters
        ssrf_params = await self._find_ssrf_params(url)
        
        for param in ssrf_params:
            # Test cloud metadata
            if await self._test_cloud_metadata(url, param):
                findings.append(Finding(
                    module="ssrf",
                    vulnerability="Server-Side Request Forgery (Cloud Metadata)",
                    severity=Severity.CRITICAL,
                    url=url,
                    evidence=f"Parameter '{param}' allows cloud metadata access",
                    remediation="Implement allowlist for external requests and block cloud metadata IPs"
                ))
            
            # Test blind SSRF with callback
            if await self._test_blind_ssrf(url, param):
                findings.append(Finding(
                    module="ssrf",
                    vulnerability="Blind Server-Side Request Forgery",
                    severity=Severity.HIGH,
                    url=url,
                    evidence=f"Parameter '{param}' makes external requests",
                    remediation="Validate and restrict external request destinations"
                ))
        
        return findings
    
    async def _find_ssrf_params(self, url: str) -> List[str]:
        """Identify potential SSRF parameters"""
        ssrf_keywords = ["url", "uri", "path", "dest", "redirect", "link", 
                        "callback", "webhook", "fetch", "api"]
        
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        
        return [p for p in params.keys() 
                if any(kw in p.lower() for kw in ssrf_keywords)]
    
    async def _test_cloud_metadata(self, url: str, param: str) -> bool:
        """Test for cloud metadata access"""
        metadata_urls = [
            "http://169.254.169.254/latest/meta-data/",  # AWS
            "http://metadata.google.internal/",  # GCP
            "http://169.254.169.254/metadata/instance"  # Azure
        ]
        
        for metadata_url in metadata_urls:
            test_url = self._inject_param(url, param, metadata_url)
            response = await self.requester.request("GET", test_url)
            
            # Check for metadata indicators
            if response["status"] == 200:
                body = response.get("body", "")
                if any(indicator in body.lower() for indicator in 
                      ["ami-id", "instance-id", "hostname", "project-id"]):
                    return True
        
        return False
    
    async def _test_blind_ssrf(self, url: str, param: str) -> bool:
        """Test blind SSRF with timing"""
        # Generate unique subdomain for callback
        unique_id = hashlib.md5(f"{url}{param}".encode()).hexdigest()[:8]
        callback_url = f"http://{unique_id}.{self.callback_domain}"
        
        test_url = self._inject_param(url, param, callback_url)
        
        start = time.time()
        response = await self.requester.request("GET", test_url)
        duration = time.time() - start
        
        # If response takes longer, might indicate external request
        return duration > 2.0
    
    def _inject_param(self, url: str, param: str, value: str) -> str:
        """Inject parameter value"""
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        params[param] = [value]
        
        new_query = urlencode(params, doseq=True)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{new_query}"


# ==================== JWT SCANNER MODULE ====================

class JWTScanner:
    def __init__(self, requester: Requester):
        self.requester = requester
    
    async def scan(self, url: str) -> List[Finding]:
        """Scan for JWT vulnerabilities"""
        findings = []
        
        # Make request to find JWT
        response = await self.requester.request("GET", url)
        
        # Extract JWT from headers or body
        jwt_token = self._extract_jwt(response)
        
        if not jwt_token:
            return findings
        
        # Test algorithm confusion
        if await self._test_alg_confusion(jwt_token, url):
            findings.append(Finding(
                module="jwt",
                vulnerability="JWT Algorithm Confusion (none)",
                severity=Severity.CRITICAL,
                url=url,
                evidence="JWT accepts 'none' algorithm",
                remediation="Explicitly validate JWT algorithm and reject 'none'"
            ))
        
        # Test weak secrets
        if await self._test_weak_secret(jwt_token):
            findings.append(Finding(
                module="jwt",
                vulnerability="JWT Weak Secret",
                severity=Severity.HIGH,
                url=url,
                evidence="JWT signed with weak/common secret",
                remediation="Use strong, randomly generated secrets (256+ bits)"
            ))
        
        return findings
    
    def _extract_jwt(self, response: Dict) -> Optional[str]:
        """Extract JWT from response"""
        # Check Authorization header
        auth_header = response.get("headers", {}).get("authorization", "")
        if "Bearer " in auth_header:
            return auth_header.split("Bearer ")[1].strip()
        
        # Check cookies
        cookies = response.get("headers", {}).get("set-cookie", "")
        jwt_pattern = r'[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+'
        match = re.search(jwt_pattern, cookies)
        
        return match.group(0) if match else None
    
    async def _test_alg_confusion(self, token: str, url: str) -> bool:
        """Test for algorithm confusion"""
        try:
            import base64
            parts = token.split('.')
            if len(parts) != 3:
                return False
            
            # Decode header and change algorithm to 'none'
            header = json.loads(base64.urlsafe_b64decode(parts[0] + '=='))
            header['alg'] = 'none'
            
            new_header = base64.urlsafe_b64encode(
                json.dumps(header).encode()
            ).decode().rstrip('=')
            
            # Create token with no signature
            none_token = f"{new_header}.{parts[1]}."
            
            # Test with modified token
            response = await self.requester.request(
                "GET", url, headers={"Authorization": f"Bearer {none_token}"}
            )
            
            return response["status"] == 200
            
        except Exception:
            return False
    
    async def _test_weak_secret(self, token: str) -> bool:
        """Test for weak JWT secrets"""
        common_secrets = ["secret", "password", "123456", "admin", "test"]
        
        try:
            import hmac
            import base64
            
            parts = token.split('.')
            if len(parts) != 3:
                return False
            
            message = f"{parts[0]}.{parts[1]}"
            signature = parts[2]
            
            for secret in common_secrets:
                test_sig = base64.urlsafe_b64encode(
                    hmac.new(secret.encode(), message.encode(), 
                            hashlib.sha256).digest()
                ).decode().rstrip('=')
                
                if test_sig == signature:
                    return True
            
            return False
            
        except Exception:
            return False


# ==================== MAIN SCANNER ENGINE ====================

class CMEngine:
    def __init__(self, rate_limit: int = 10, proxy: Optional[str] = None,
                 auth: Optional[str] = None):
        self.rate_limit = rate_limit
        self.proxy = proxy
        self.auth = auth
        self.findings = []
    
    async def scan(self, url: str, modules: Optional[List[str]] = None):
        """Run vulnerability scan"""
        print(f"\n[*] Starting CM-Engine scan on {url}")
        print(f"[*] Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        async with Requester(self.rate_limit, self.proxy, self.auth) as requester:
            scanners = {
                "param_pollution": ParameterPollutionScanner(requester),
                "cache_poisoning": CachePoisoningScanner(requester),
                "ssrf": SSRFScanner(requester),
                "jwt": JWTScanner(requester)
            }
            
            # Run specified modules or all
            active_modules = modules if modules else scanners.keys()
            
            for module_name in active_modules:
                if module_name in scanners:
                    print(f"[+] Running {module_name} scanner...")
                    scanner = scanners[module_name]
                    findings = await scanner.scan(url)
                    self.findings.extend(findings)
                    
                    if findings:
                        print(f"    Found {len(findings)} issue(s)")
                    else:
                        print(f"    No issues found")
        
        return self.findings
    
    def report(self, format: str = "text") -> str:
        """Generate scan report"""
        if format == "json":
            return json.dumps(
                [asdict(f) for f in self.findings],
                indent=2,
                default=str
            )
        
        # Text format
        report = "\n" + "="*60 + "\n"
        report += "CM-ENGINE VULNERABILITY SCAN REPORT\n"
        report += "="*60 + "\n\n"
        
        if not self.findings:
            report += "No vulnerabilities found.\n"
            return report
        
        # Group by severity
        by_severity = {}
        for finding in self.findings:
            severity = finding.severity.value
            if severity not in by_severity:
                by_severity[severity] = []
            by_severity[severity].append(finding)
        
        # Display by severity
        severity_order = ["critical", "high", "medium", "low", "info"]
        colors = {
            "critical": "\033[91m",  # Red
            "high": "\033[93m",      # Yellow
            "medium": "\033[94m",    # Blue
            "low": "\033[92m",       # Green
            "info": "\033[96m",      # Cyan
            "reset": "\033[0m"
        }
        
        for severity in severity_order:
            if severity in by_severity:
                findings = by_severity[severity]
                color = colors.get(severity, "")
                reset = colors["reset"]
                
                report += f"{color}[{severity.upper()}] {len(findings)} issue(s){reset}\n"
                report += "-" * 60 + "\n"
                
                for i, finding in enumerate(findings, 1):
                    report += f"\n{i}. {finding.vulnerability}\n"
                    report += f"   Module: {finding.module}\n"
                    report += f"   URL: {finding.url}\n"
                    report += f"   Evidence: {finding.evidence}\n"
                    report += f"   Remediation: {finding.remediation}\n"
                
                report += "\n"
        
        return report


# ==================== CLI INTERFACE ====================

async def main():
    parser = argparse.ArgumentParser(
        description="CM-Engine - Advanced Web Vulnerability Scanner"
    )
    parser.add_argument("-u", "--url", required=True, help="Target URL")
    parser.add_argument("-m", "--modules", nargs="+", 
                       help="Specific modules to run")
    parser.add_argument("-o", "--output", choices=["text", "json"],
                       default="text", help="Output format")
    parser.add_argument("-r", "--rate-limit", type=int, default=10,
                       help="Requests per second")
    parser.add_argument("--proxy", help="HTTP proxy")
    parser.add_argument("--auth", help="Authentication (Bearer token or user:pass)")
    
    args = parser.parse_args()
    
    # Initialize engine
    engine = CMEngine(
        rate_limit=args.rate_limit,
        proxy=args.proxy,
        auth=args.auth
    )
    
    # Run scan
    await engine.scan(args.url, args.modules)
    
    # Generate report
    report = engine.report(args.output)
    print(report)


if __name__ == "__main__":
    asyncio.run(main())