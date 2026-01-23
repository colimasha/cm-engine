"""
Intelligence correlation engine
Connects OSINT findings with vulnerability data
"""

import logging
from typing import Dict, Any, List
from cm_engine.osint import UsernameRecon, EmailRecon, DomainRecon
from cm_engine.scanning import JWTScanner, APIScanner, BusinessLogicTester

logger = logging.getLogger(__name__)


class Correlator:
    """Correlates OSINT and scanning results to identify attack vectors"""

    def __init__(self):
        self.username_recon = UsernameRecon()
        self.email_recon = EmailRecon()
        self.domain_recon = DomainRecon()
        self.jwt_scanner = JWTScanner()
        self.api_scanner = APIScanner()

    def correlate_employee_to_attack_surface(
        self, username: str, check_company: bool = True
    ) -> Dict[str, Any]:
        """
        Smart workflow: Find employee profile → Extract company → Enumerate infrastructure
        
        Args:
            username: Target username
            check_company: Also enumerate company domain
            
        Returns:
            Complete attack surface for the employee and company
        """
        logger.info(f"Correlating attack surface for: {username}")

        report = {
            "target": username,
            "workflow": "employee_to_infrastructure",
            "findings": {},
        }

        # Step 1: Find social profiles
        logger.info("Step 1: Finding social profiles")
        profiles = self.username_recon.search(username)
        report["findings"]["profiles"] = profiles

        # Step 2: If GitHub found, scan repos for secrets
        if profiles.get("tools"):
            for tool_result in profiles["tools"].values():
                if tool_result.get("platforms_found"):
                    if "GitHub" in str(tool_result.get("platforms_found", {})):
                        logger.info("Step 2: GitHub found - scanning for secrets")
                        # TODO: Integrate truffleHog
                        report["findings"]["github_secrets"] = {
                            "status": "need_trufflehog_integration"
                        }

        # Step 3: Extract company from LinkedIn or email domain
        company = None
        if profiles.get("tools"):
            # Try to extract company name from profile data
            # This would be enhanced with LinkedIn parsing
            pass

        # Step 4: If company found, enumerate domain
        if company and check_company:
            logger.info(f"Step 3: Enumerating company domain: {company}")
            domain_result = self.domain_recon.full_recon(company)
            report["findings"]["company_infrastructure"] = domain_result

        return report

    def correlate_email_to_infrastructure(self, email: str) -> Dict[str, Any]:
        """
        Smart workflow: Extract domain → Enumerate infrastructure → Test vulnerabilities
        
        Args:
            email: Target email address
            
        Returns:
            Complete infrastructure analysis
        """
        logger.info(f"Correlating email: {email}")

        report = {
            "target": email,
            "workflow": "email_to_vulnerabilities",
            "findings": {},
        }

        # Step 1: Check where email is registered
        logger.info("Step 1: Checking email registrations")
        email_check = self.email_recon.check_email(email)
        report["findings"]["email_platforms"] = email_check

        # Step 2: Extract domain from email
        domain = email.split("@")[1] if "@" in email else None
        if domain:
            logger.info(f"Step 2: Enumerating domain: {domain}")
            domain_result = self.domain_recon.full_recon(domain)
            report["findings"]["domain_infrastructure"] = domain_result

            # Step 3: Scan discovered endpoints
            live_hosts = domain_result.get("live_hosts", {}).get("live_hosts", [])
            if live_hosts:
                logger.info(f"Step 3: Scanning {len(live_hosts)} live hosts")
                api_results = self.api_scanner.discover_endpoints(live_hosts[0])
                report["findings"]["api_endpoints"] = api_results

        return report

    def correlate_leaked_jwt(self, token: str, company_domain: str = None) -> Dict[str, Any]:
        """
        Smart workflow: Analyze leaked JWT → Find associated accounts → Map infrastructure
        
        Args:
            token: JWT token found in breach
            company_domain: Associated company domain
            
        Returns:
            Attack surface from JWT
        """
        logger.info("Analyzing leaked JWT")

        report = {
            "token": token[:50] + "...",
            "workflow": "jwt_to_attack_surface",
            "findings": {},
        }

        # Step 1: Analyze token
        logger.info("Step 1: Analyzing JWT")
        jwt_analysis = self.jwt_scanner.analyze_token(token)
        report["findings"]["jwt_analysis"] = jwt_analysis

        # Step 2: Extract email from payload if available
        email = jwt_analysis.get("payload", {}).get("email")
        if email:
            logger.info(f"Step 2: Found email in JWT: {email}")
            # Correlate that email
            email_correlation = self.correlate_email_to_infrastructure(email)
            report["findings"]["email_correlation"] = email_correlation

        # Step 3: If company domain known, test it
        if company_domain:
            logger.info(f"Step 3: Testing company domain: {company_domain}")
            domain_result = self.domain_recon.full_recon(company_domain)
            report["findings"]["company_infrastructure"] = domain_result

        return report

    def generate_attack_chain(self, findings: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Generate recommended attack chains based on findings
        
        Args:
            findings: Correlated findings from reconnaissance
            
        Returns:
            List of recommended attack chains
        """
        chains = []

        # Example: If GitHub found and secrets leaked
        if "github_secrets" in findings:
            chains.append(
                {
                    "chain": "GitHub Credential Exploitation",
                    "steps": [
                        "Use leaked GitHub token for API access",
                        "Enumerate private repositories",
                        "Search for additional secrets in repos",
                        "Identify deployment keys for production access",
                    ],
                    "severity": "CRITICAL",
                }
            )

        # Example: If IDOR found
        if findings.get("vulnerabilities", {}).get("idor"):
            chains.append(
                {
                    "chain": "IDOR Data Extraction",
                    "steps": [
                        "Enumerate all accessible object IDs",
                        "Extract user data (emails, phone numbers)",
                        "Identify admin/special accounts",
                        "Access restricted functionality",
                    ],
                    "severity": "HIGH",
                }
            )

        # Example: If JWT has weak signature
        if findings.get("jwt_vulnerabilities"):
            chains.append(
                {
                    "chain": "JWT Forgery",
                    "steps": [
                        "Crack JWT secret if weak",
                        "Create admin token",
                        "Escalate privileges",
                        "Access sensitive APIs",
                    ],
                    "severity": "CRITICAL",
                }
            )

        return chains

    def create_report(self, correlation_result: Dict[str, Any]) -> str:
        """
        Generate formatted security report
        
        Args:
            correlation_result: Result from correlation workflow
            
        Returns:
            Formatted report
        """
        report = f"""
        ╔══════════════════════════════════════════╗
        ║     CM-ENGINE SECURITY ASSESSMENT        ║
        ╚══════════════════════════════════════════╝
        
        Target: {correlation_result.get('target', 'N/A')}
        Workflow: {correlation_result.get('workflow', 'N/A')}
        
        ═══ FINDINGS ═══
        """

        for finding_type, finding_data in correlation_result.get("findings", {}).items():
            report += f"\n\n📊 {finding_type.upper()}\n"
            report += f"   {finding_data}\n"

        return report
