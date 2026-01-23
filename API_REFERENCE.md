# CM-Engine API Reference

Quick reference for using CM-Engine modules directly in Python.

---

## OSINT Modules

### UsernameRecon
```python
from cm_engine.osint import UsernameRecon

recon = UsernameRecon(prefer_maigret=True)

# Search single tool (Maigret)
result = recon.maigret.search("john_doe")

# Search single tool (Sherlock)
result = recon.sherlock.search("john_doe")

# Search with both tools
result = recon.search("john_doe", use_both=True)

# Returns
{
    "username": "john_doe",
    "tools": {
        "maigret": {
            "username": "john_doe",
            "platforms_found": {...},
            "total": 15
        },
        "sherlock": {
            "username": "john_doe", 
            "platforms_found": {...},
            "total": 12
        }
    }
}
```

### EmailRecon
```python
from cm_engine.osint import EmailRecon

recon = EmailRecon()

# Check email registrations
result = recon.check_email("user@example.com", check_breaches=True)

# Check email on single platform
result = recon.holehe.check("user@example.com")

# Search breaches
result = recon.h8mail.search("user@example.com")

# Harvest emails from domain
result = recon.enumerate_domain_emails("example.com")

# Returns
{
    "email": "user@example.com",
    "platforms": {
        "email": "user@example.com",
        "found_on": [...],
        "total": 5
    },
    "breaches": {
        "email": "user@example.com",
        "breaches": [...]
    }
}
```

### DomainRecon
```python
from cm_engine.osint import DomainRecon

recon = DomainRecon(prefer_subfinder=True)

# Find subdomains (single tool)
result = recon.subfinder.enumerate("example.com")
result = recon.amass.enumerate("example.com")

# Find with both tools
result = recon.enumerate_subdomains("example.com", use_both=True)

# Full reconnaissance (subdomains + live hosts + DNS)
result = recon.full_recon("example.com")

# Probe hosts for HTTP
result = recon.httpx.probe(["example.com", "www.example.com"])

# Resolve DNS
result = recon.dnsx.resolve(["example.com"])

# Returns
{
    "domain": "example.com",
    "subdomains": {
        "subfinder": {
            "domain": "example.com",
            "subdomains": [...],
            "total": 145
        },
        "amass": {
            "domain": "example.com",
            "subdomains": [...],
            "total": 128
        }
    },
    "live_hosts": {
        "total_probed": 273,
        "live_hosts": [...],
        "total_live": 34
    },
    "dns_records": {
        "hosts": [...],
        "total": 34
    }
}
```

---

## Scanning Modules

### JWTScanner
```python
from cm_engine.scanning import JWTScanner

scanner = JWTScanner()

# Analyze JWT structure
result = scanner.analyze_token(token)

# Test if secret is weak
result = scanner.test_secret(token)
result = scanner.test_secret(token, wordlist_path="/path/to/wordlist.txt")

# Returns
{
    "token": "eyJhbGc...",
    "parts_count": 3,
    "header": {
        "alg": "HS256",
        "typ": "JWT"
    },
    "payload": {
        "sub": "user123",
        "exp": 1234567890,
        "email": "user@example.com"
    },
    "vulnerabilities": [
        {
            "type": "MEDIUM",
            "vulnerability": "Missing expiration (exp) claim",
            "description": "Token does not expire",
            "remediation": "Add exp claim with short lifetime"
        }
    ]
}
```

### APIScanner
```python
from cm_engine.scanning import APIScanner

scanner = APIScanner()

# Discover endpoints
result = scanner.discover_endpoints("https://api.example.com")
result = scanner.discover_endpoints("https://api.example.com", wordlist="/path/to/wordlist.txt")

# Test specific endpoint for vulnerabilities
result = scanner.test_common_vulns("https://api.example.com/users/1", method="GET")

# FFuf endpoint fuzzing
result = scanner.ffuf.fuzz_endpoints("https://example.com", extension=".php")

# Kiterunner API discovery
result = scanner.kiterunner.scan("https://api.example.com")

# Returns
{
    "target": "https://api.example.com",
    "endpoint": "https://api.example.com/users/1",
    "method": "GET",
    "tests": [
        {
            "name": "Missing Authentication",
            "vulnerable": True,
            "description": "Endpoint returned 200 without credentials"
        },
        {
            "name": "Insecure Direct Object Reference (IDOR)",
            "vulnerable": True,
            "description": "Different ID returned same status"
        }
    ]
}
```

### BusinessLogicTester
```python
from cm_engine.scanning import BusinessLogicTester

tester = BusinessLogicTester("https://example.com")

# Test price manipulation
result = tester.test_price_manipulation("/api/purchase", price_param="price")

# Test workflow bypass
result = tester.test_workflow_bypass(["/checkout/cart", "/checkout/payment", "/checkout/confirm"])

# Test IDOR
result = tester.test_idor("/api/users/{id}/profile", id_param="id", id_range=(1, 100))

# Run all tests
result = tester.run_all_tests()

# Returns
{
    "test": "Price Manipulation",
    "endpoint": "/api/purchase",
    "vulnerable": True,
    "details": [
        {
            "payload": "negative_price",
            "status": 200,
            "description": "System accepted negative_price"
        }
    ]
}
```

---

## Correlation Module

### Correlator
```python
from cm_engine.correlation import Correlator

correlator = Correlator()

# Employee → Infrastructure correlation
result = correlator.correlate_employee_to_attack_surface("john_doe", check_company=True)

# Email → Infrastructure correlation
result = correlator.correlate_email_to_infrastructure("user@example.com")

# JWT → Infrastructure correlation
result = correlator.correlate_leaked_jwt(token, company_domain="example.com")

# Generate attack chains from findings
chains = correlator.generate_attack_chain(findings_dict)

# Create formatted report
report = correlator.create_report(correlation_result)

# Returns
{
    "target": "john_doe",
    "workflow": "employee_to_infrastructure",
    "findings": {
        "profiles": {...},
        "github_secrets": {...},
        "company_infrastructure": {...}
    }
}
```

---

## Utility Modules

### ToolRunner
```python
from cm_engine.utils import ToolRunner

runner = ToolRunner(timeout=120)

# Run a tool
result = runner.run(
    tool_name="subfinder",
    command=["subfinder", "-d", "example.com", "-json"],
    capture_output=True
)

# Check if tool is installed
is_installed = runner.check_tool_installed("subfinder")

# Returns ToolResult
result.tool_name      # "subfinder"
result.command        # ["subfinder", "-d", "example.com", "-json"]
result.stdout         # JSON output string
result.stderr         # Error output
result.returncode     # Exit code
result.success        # Boolean
result.as_json()      # Parse stdout as JSON
```

### Parsers
```python
from cm_engine.utils import parse_json_output, parse_csv_output, parse_newline_output, merge_results

# Parse JSON
data = parse_json_output(output_str, tool_name="subfinder")

# Parse CSV
data = parse_csv_output(output_str, tool_name="nmap")

# Parse newline-separated
data = parse_newline_output(output_str)  # ["line1", "line2", ...]

# Merge and deduplicate results
merged = merge_results([result1, result2, result3], dedup_key="url")
```

### Config
```python
from cm_engine.utils import Config

# Load config from file or defaults
config = Config()

# Load from specific path
config = Config(config_path="/path/to/config.yaml")

# Get values
timeout = config.get("tools.sherlock.timeout")  # 300
format = config.get("output.format", default="json")  # "json"

# Get tool-specific config
tool_config = config.get_tool_config("subfinder")
print(tool_config.enabled)   # True
print(tool_config.timeout)   # 120

# Save config
config.save()
config.save("/custom/path/config.yaml")
```

---

## Common Patterns

### Pattern 1: Full Reconnaissance Pipeline
```python
from cm_engine.osint import UsernameRecon, DomainRecon
from cm_engine.correlation import Correlator

# Find employee
username_recon = UsernameRecon()
profiles = username_recon.search("john_doe")

# Get company domain
company_domain = extract_domain_from_linkedin(profiles)

# Enumerate infrastructure
domain_recon = DomainRecon()
infrastructure = domain_recon.full_recon(company_domain)

# Correlate
correlator = Correlator()
result = correlator.correlate_employee_to_attack_surface("john_doe")
```

### Pattern 2: API Security Assessment
```python
from cm_engine.scanning import APIScanner, BusinessLogicTester

scanner = APIScanner()
tester = BusinessLogicTester("https://api.example.com")

# Discover endpoints
endpoints = scanner.discover_endpoints("https://api.example.com")

# Test endpoints
for endpoint in endpoints:
    result = scanner.test_common_vulns(endpoint)

# Test business logic
logic_results = tester.run_all_tests()
```

### Pattern 3: Custom Workflow
```python
from cm_engine.osint import EmailRecon
from cm_engine.scanning import APIScanner

# Extract domain from email
email = "user@target.com"
domain = email.split("@")[1]

# Enumerate domain
from cm_engine.osint import DomainRecon
domain_recon = DomainRecon()
infrastructure = domain_recon.full_recon(domain)

# Get live hosts and scan
live_hosts = infrastructure["live_hosts"]["live_hosts"]
scanner = APIScanner()
api_results = scanner.discover_endpoints(live_hosts[0])
```

---

## Error Handling

All modules gracefully handle errors:

```python
result = recon.search("username")

# If tool not installed
if "error" in result:
    print(f"Error: {result['error']}")
    # Handle gracefully - other tools may still work

# If tool succeeded
if result.get("success", True):
    print(f"Found {result['total']} platforms")
```

---

## Configuration

Create `~/.cm-engine/config.yaml`:

```yaml
tools:
  sherlock:
    enabled: true
    timeout: 300
    extra_args:
      timeout: 300

  subfinder:
    enabled: true
    timeout: 120

output:
  format: json
  dir: ./reports
  verbose: false

api_keys:
  shodan: "your-key-here"
```

Then use in code:

```python
from cm_engine.utils import Config

config = Config()
sherlock_timeout = config.get("tools.sherlock.timeout")
```

---

## Dependencies

Core:
- `click` - CLI framework
- `pyyaml` - Config parsing
- `httpx` - HTTP requests
- `rich` - Pretty output

Optional (for external tools):
- `sherlock-project`
- `holehe`
- `maigret`
- etc. (See requirements.txt)

---

## Examples

See [ARCHITECTURE.md](ARCHITECTURE.md) for comprehensive examples and workflows.

See [QUICKSTART.md](QUICKSTART.md) for CLI examples.
