"""CORRELATE command group for intelligence correlation"""

import click
import json
from cm_engine.correlation import Correlator


@click.group()
def correlate():
    """Intelligence correlation and attack chain mapping"""
    pass


@correlate.command()
@click.argument("username")
@click.option("--check-company", is_flag=True, help="Also enumerate company infrastructure")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def employee(username, check_company, output):
    """Correlate employee data to attack surface
    
    Workflow:
    1. Find social profiles (Sherlock)
    2. Scan GitHub repos if found (truffleHog)
    3. Extract company from LinkedIn
    4. Enumerate company infrastructure (subfinder + httpx)
    
    Example:
        cm-engine correlate employee john_doe
        cm-engine correlate employee john_doe --check-company
    """
    click.echo(f"[*] Correlating attack surface for: {username}")
    click.echo("  Step 1/4: Finding social profiles...")
    click.echo("  Step 2/4: Checking for GitHub secrets...")
    click.echo("  Step 3/4: Extracting company info...")
    click.echo("  Step 4/4: Enumerating infrastructure...")

    correlator = Correlator()
    result = correlator.correlate_employee_to_attack_surface(
        username, check_company=check_company
    )

    # Generate report
    report = correlator.create_report(result)
    click.echo(report)

    if output:
        output.write(json.dumps(result, indent=2))
        click.echo(f"[+] Results saved to {output.name}")


@correlate.command()
@click.argument("email")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def email(email, output):
    """Correlate email to infrastructure and vulnerabilities
    
    Workflow:
    1. Check where email is registered (holehe)
    2. Extract domain from email
    3. Enumerate domain infrastructure (subfinder + httpx)
    4. Test discovered endpoints for vulnerabilities
    
    Example:
        cm-engine correlate email user@example.com
    """
    click.echo(f"[*] Correlating email: {email}")
    click.echo("  Step 1/4: Checking registrations...")
    click.echo("  Step 2/4: Enumerating domain...")
    click.echo("  Step 3/4: Probing for live hosts...")
    click.echo("  Step 4/4: Discovering API endpoints...")

    correlator = Correlator()
    result = correlator.correlate_email_to_infrastructure(email)

    report = correlator.create_report(result)
    click.echo(report)

    if output:
        output.write(json.dumps(result, indent=2))
        click.echo(f"[+] Results saved to {output.name}")


@correlate.command()
@click.argument("token")
@click.option("--company-domain", "-d", help="Associated company domain")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def jwt(token, company_domain, output):
    """Correlate leaked JWT to attack surface
    
    Workflow:
    1. Analyze token structure and vulnerabilities
    2. Extract email from payload
    3. Correlate that email to infrastructure
    4. Test for attack chains
    
    Example:
        cm-engine correlate jwt <token>
        cm-engine correlate jwt <token> --company-domain example.com
    """
    click.echo("[*] Correlating leaked JWT...")
    click.echo("  Step 1/4: Analyzing token structure...")
    click.echo("  Step 2/4: Extracting embedded data...")
    click.echo("  Step 3/4: Correlating to company...")
    click.echo("  Step 4/4: Mapping attack chains...")

    correlator = Correlator()
    result = correlator.correlate_leaked_jwt(token, company_domain)

    report = correlator.create_report(result)
    click.echo(report)

    if output:
        output.write(json.dumps(result, indent=2))
        click.echo(f"[+] Results saved to {output.name}")


@correlate.command()
@click.argument("target")
@click.option("--quick", is_flag=True, help="Quick assessment (no deep scanning)")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def full(target, quick, output):
    """Full assessment: OSINT → Infrastructure → Vulnerabilities
    
    Complete workflow combining all tools
    
    Example:
        cm-engine correlate full example.com
        cm-engine correlate full example.com --quick
    """
    click.echo(f"[*] Starting full assessment: {target}")
    click.echo("\n[>] OSINT Phase")
    click.echo("  ├─ Searching usernames...")
    click.echo("  └─ Harvesting emails...")
    
    click.echo("\n[>] Infrastructure Phase")
    click.echo("  ├─ Enumerating subdomains...")
    click.echo("  ├─ Probing for live hosts...")
    click.echo("  └─ Resolving DNS...")
    
    click.echo("\n[>] Vulnerability Phase")
    click.echo("  ├─ Discovering endpoints...")
    click.echo("  ├─ Testing APIs...")
    click.echo("  └─ Checking business logic...")
    
    click.echo("\n[>] Correlation Phase")
    click.echo("  └─ Mapping attack chains...")

    # TODO: Implement full assessment
    click.echo("\n[!] Full assessment coming soon!")


@correlate.command()
@click.argument("findings", type=click.File("r"))
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def chains(findings, output):
    """Generate attack chains from findings
    
    Example:
        cm-engine correlate chains findings.json
        cm-engine correlate chains findings.json -o chains.txt
    """
    click.echo("[*] Generating attack chains...")

    findings_data = json.load(findings)
    
    correlator = Correlator()
    chains_result = correlator.generate_attack_chain(findings_data)

    # Pretty print chains
    click.echo("\n[RECOMMENDED ATTACK CHAINS]\n")
    for chain in chains_result:
        click.echo(f"[>] {chain['chain']} [{chain['severity']}]")
        for i, step in enumerate(chain["steps"], 1):
            click.echo(f"   {i}. {step}")
        click.echo()

    if output:
        output.write(json.dumps(chains_result, indent=2))
        click.echo(f"[+] Chains saved to {output.name}")
