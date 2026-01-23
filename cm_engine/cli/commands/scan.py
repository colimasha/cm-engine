"""SCAN command group for vulnerability scanning"""

import click
import json
from cm_engine.scanning import JWTScanner, APIScanner, BusinessLogicTester


@click.group()
def scan():
    """Vulnerability scanning operations"""
    pass


@scan.command()
@click.argument("token")
@click.option("--test-secret", is_flag=True, help="Try to brute-force secret")
@click.option("--wordlist", "-w", type=click.Path(exists=True), help="Wordlist for brute-force")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def jwt(token, test_secret, wordlist, output):
    """Analyze JWT token for vulnerabilities
    
    Example:
        cm-engine scan jwt <token>
        cm-engine scan jwt <token> --test-secret
        cm-engine scan jwt <token> --test-secret -w wordlist.txt
    """
    click.echo("[*] Analyzing JWT token...")

    scanner = JWTScanner()
    result = scanner.analyze_token(token)

    if test_secret:
        click.echo("  └─ Attempting to crack secret...")
        secret_result = scanner.test_secret(token, wordlist)
        result["secret_test"] = secret_result

    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"[+] Results saved to {output.name}")
    else:
        click.echo(output_text)


@scan.command()
@click.argument("url")
@click.option("--wordlist", "-w", type=click.Path(exists=True), help="Custom wordlist")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def api(url, wordlist, output):
    """Discover and test API endpoints
    
    Example:
        cm-engine scan api https://api.example.com
        cm-engine scan api https://api.example.com -w wordlist.txt
    """
    click.echo(f"[*] Scanning API: {url}")

    scanner = APIScanner()
    
    click.echo("  ├─ Discovering endpoints...")
    result = scanner.discover_endpoints(url, wordlist)
    
    click.echo("  └─ Testing for common vulnerabilities...")
    # TODO: Add vulnerability testing
    
    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"[+] Results saved to {output.name}")
    else:
        click.echo(output_text)


@scan.command()
@click.argument("target")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def business_logic(target, output):
    """Test for business logic vulnerabilities
    
    Example:
        cm-engine scan business-logic https://target.com
    """
    click.echo(f"[*] Testing business logic: {target}")

    tester = BusinessLogicTester(target)
    
    click.echo("  ├─ Testing price manipulation...")
    click.echo("  ├─ Testing workflow bypass...")
    click.echo("  └─ Testing IDOR...")
    
    result = tester.run_all_tests()

    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"[+] Results saved to {output.name}")
    else:
        click.echo(output_text)


@scan.command()
@click.argument("target")
@click.option("--wordlist", "-w", type=click.Path(exists=True), help="Wordlist for fuzzing")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
def endpoints(target, wordlist, output):
    """Fuzz for hidden endpoints
    
    Example:
        cm-engine scan endpoints https://target.com
        cm-engine scan endpoints https://target.com -w wordlist.txt
    """
    click.echo(f"[*] Fuzzing endpoints: {target}")

    scanner = APIScanner()
    result = scanner.ffuf.fuzz_endpoints(target, wordlist)

    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
        click.echo(f"[+] Results saved to {output.name}")
    else:
        click.echo(output_text)
