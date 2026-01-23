"""RECON command group for OSINT operations"""

import click
import json
from cm_engine.osint import UsernameRecon, EmailRecon, DomainRecon
from cm_engine.utils.config import Config


@click.group()
def recon():
    """Reconnaissance and OSINT operations"""
    pass


@recon.command()
@click.argument("username")
@click.option("--use-both", is_flag=True, help="Use both Sherlock and Maigret")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def user(username, use_both, output):
    """Search for username across platforms
    
    Example:
        cm-engine recon user john_doe
        cm-engine recon user john_doe --use-both
    """
    click.echo(f"[*] Searching for username: {username}")

    recon_obj = UsernameRecon(prefer_maigret=True)
    result = recon_obj.search(username, use_both=use_both)

    # Pretty print or save
    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"✅ Results saved to {output.name}")
    else:
        click.echo(output_text)


@recon.command()
@click.argument("domain")
@click.option("--use-both", is_flag=True, help="Use both Subfinder and Amass")
@click.option("--full", is_flag=True, help="Full reconnaissance (probe + DNS)")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def domain(domain, use_both, full, output):
    """Enumerate subdomains and reconnaissance
    
    Example:
        cm-engine recon domain example.com
        cm-engine recon domain example.com --full
        cm-engine recon domain example.com --use-both
    """
    click.echo(f"[*] Enumerating domain: {domain}")

    recon_obj = DomainRecon(prefer_subfinder=True)

    if full:
        click.echo("  ├─ Finding subdomains...")
        click.echo("  ├─ Probing for live hosts...")
        click.echo("  └─ Resolving DNS records...")
        result = recon_obj.full_recon(domain)
    else:
        click.echo("  └─ Finding subdomains...")
        result = recon_obj.enumerate_subdomains(domain, use_both=use_both)

    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"[+] Results saved to {output.name}")
    else:
        click.echo(output_text)


@recon.command()
@click.argument("email")
@click.option("--check-breaches", is_flag=True, help="Check in breach databases")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def email(email, check_breaches, output):
    """Check email registrations and breaches
    
    Example:
        cm-engine recon email user@example.com
        cm-engine recon email user@example.com --check-breaches
    """
    click.echo(f"[*] Checking email: {email}")

    recon_obj = EmailRecon()
    result = recon_obj.check_email(email, check_breaches=check_breaches)

    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"[+] Results saved to {output.name}")
    else:
        click.echo(output_text)


@recon.command()
@click.argument("domain")
@click.option("--sources", "-s", multiple=True, help="Specific sources to use")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def emails_domain(domain, sources, output):
    """Find emails for a domain
    
    Example:
        cm-engine recon emails-domain example.com
        cm-engine recon emails-domain example.com -s linkedin -s github
    """
    click.echo(f"[*] Finding emails for: {domain}")

    recon_obj = EmailRecon()
    sources_list = list(sources) if sources else None
    result = recon_obj.harvester.search(domain, sources_list)

    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"[+] Results saved to {output.name}")
    else:
        click.echo(output_text)
