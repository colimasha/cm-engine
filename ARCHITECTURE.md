# CM-ENGINE: Hybrid OSINT & Vulnerability Scanner

## Vision

CM-Engine is a **tool orchestration and intelligence correlation platform** that wraps existing open-source OSINT and security tools, adding an intelligent layer that connects reconnaissance findings with vulnerability discoveries.

**We don't reinvent the wheel** - we make existing tools work together seamlessly.

## Key Philosophy

- **Use existing tools** - Sherlock, Amass, FFuf, JWT_tool, etc.
- **Add intelligence** - Correlate findings across tools
- **Simple Python wrapper** - Clean CLI that orchestrates everything  
- **Automate workflows** - Connect OSINT → Infrastructure → Vulnerabilities

---

## Installation

### Prerequisites
- Python 3.8+
- External tools (optional, but recommended):
  ```bash
  # OSINT Tools
  pip install sherlock-project maigret holehe

  # Subdomain enumeration (Go required)
  go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
  go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest
  go install -v github.com/projectdiscovery/dnsx/cmd/dnsx@latest

  # Scanning
  go install -v github.com/ffuf/ffuf@latest

  # Secrets
  go install -v github.com/trufflesecurity/trufflehog/v3/cmd/trufflehog@latest
  ```

### CM-Engine Setup

```bash
# Clone or navigate to repo
cd cm-engine

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .

# Verify installation
cm-engine --help
```

---

## Command Structure

### RECON: OSINT & Reconnaissance

```bash
# Search for username across platforms
cm-engine recon user john_doe
cm-engine recon user john_doe --use-both  # Use both Sherlock and Maigret

# Enumerate domain subdomains
cm-engine recon domain example.com
cm-engine recon domain example.com --full  # Full recon (probe + DNS)

# Check email registrations
cm-engine recon email user@example.com
cm-engine recon email user@example.com --check-breaches

# Find emails for domain
cm-engine recon emails-domain example.com
cm-engine recon emails-domain example.com -s linkedin -s github
```

### SCAN: Vulnerability Scanning

```bash
# Analyze JWT token
cm-engine scan jwt <token>
cm-engine scan jwt <token> --test-secret -w wordlist.txt

# Scan API endpoints
cm-engine scan api https://api.example.com
cm-engine scan api https://api.example.com -w wordlist.txt

# Test business logic
cm-engine scan business-logic https://target.com

# Fuzz for endpoints
cm-engine scan endpoints https://target.com -w wordlist.txt
```

### CORRELATE: Intelligence Correlation

```bash
# Employee → Attack Surface
cm-engine correlate employee john_doe --check-company

# Email → Infrastructure → Vulnerabilities
cm-engine correlate email user@example.com

# Leaked JWT → Company Infrastructure
cm-engine correlate jwt <token> --company-domain example.com

# Full assessment (coming soon)
cm-engine correlate full example.com

# Generate attack chains from findings
cm-engine correlate chains findings.json
```

---

## Architecture

### Module Structure

```
cm_engine/
├── osint/              # OSINT modules
│   ├── username_enum.py    # Sherlock, Maigret wrappers
│   ├── email_intel.py      # Holehe, H8mail, theHarvester
│   └── domain_recon.py     # Subfinder, Amass, httpx, dnsx
│
├── scanning/           # Vulnerability scanning
│   ├── jwt_scanner.py      # JWT analysis + jwt_tool
│   ├── api_scanner.py      # FFuf, Kiterunner wrappers
│   └── business_logic.py   # Custom business logic tests
│
├── correlation/        # Intelligence correlation
│   └── correlator.py   # Connects OSINT + scanning
│
├── utils/              # Utilities
│   ├── tool_runner.py      # Subprocess orchestration
│   ├── parsers.py          # Output parsing (JSON, CSV, etc)
│   └── config.py           # Configuration management
│
└── cli/                # Click CLI framework
    └── commands/
        ├── recon.py
        ├── scan.py
        └── correlate.py
```

### Data Flow

```
┌─────────────────────────────────────────────┐
│   OSINT PHASE (recon commands)              │
├─────────────────────────────────────────────┤
│ • Username search (Sherlock/Maigret)        │
│ • Email enumeration (holehe, theHarvester)  │
│ • Subdomain discovery (Subfinder/Amass)     │
│ • Live host detection (httpx)               │
│ • DNS resolution (dnsx)                     │
└────────────────────────┬────────────────────┘
                         ▼
┌─────────────────────────────────────────────┐
│   SCANNING PHASE (scan commands)            │
├─────────────────────────────────────────────┤
│ • JWT vulnerability analysis                │
│ • API endpoint discovery (FFuf/Kiterunner)  │
│ • Business logic testing                    │
│ • SQL injection / XSS tests                 │
└────────────────────────┬────────────────────┘
                         ▼
┌─────────────────────────────────────────────┐
│   CORRELATION PHASE (correlate commands)    │
├─────────────────────────────────────────────┤
│ • Link findings across tools                │
│ • Generate attack chains                    │
│ • Identify high-impact vectors              │
│ • Create unified report                     │
└─────────────────────────────────────────────┘
```

---

## Usage Examples

### Example 1: Investigate Employee

```bash
# Find what platforms they're on
cm-engine recon user john_doe

# If GitHub found, scan their repos
# (Next: integrate truffleHog)

# Find their company infrastructure
cm-engine recon domain example.com --full

# Correlate everything
cm-engine correlate employee john_doe --check-company
```

### Example 2: Domain Enumeration & Testing

```bash
# Get complete domain picture
cm-engine recon domain target.com --full

# Discover API endpoints on live hosts
cm-engine scan api https://api.target.com

# Test business logic
cm-engine scan business-logic https://target.com

# Correlate findings
cm-engine correlate email admin@target.com
```

### Example 3: JWT Analysis

```bash
# Analyze leaked token
cm-engine scan jwt eyJhbGc...

# Test if secret is weak
cm-engine scan jwt eyJhbGc... --test-secret

# Correlate to company infrastructure
cm-engine correlate jwt eyJhbGc... --company-domain example.com
```

---

## Configuration

Create `cm-engine.yaml` in project root or `~/.cm-engine/config.yaml`:

```yaml
tools:
  sherlock:
    enabled: true
    timeout: 300
  
  subfinder:
    enabled: true
    timeout: 120

output:
  format: json
  dir: ./reports
  verbose: false

api_keys:
  # Add optional API keys here
  # shodan: ""
```

See `cm-engine.example.yaml` for full configuration options.

---

## Integration Architecture

### Tool Wrappers

Each external tool is wrapped in a dedicated class that:

1. **Checks if tool is installed** - Graceful fallback if not available
2. **Constructs proper command** - Correct flags for tool
3. **Runs via subprocess** - Safe execution with timeout
4. **Parses output** - Converts to JSON/unified format
5. **Handles errors** - Returns usable error messages

Example:
```python
class SherlockWrapper:
    def __init__(self):
        self.runner = ToolRunner(timeout=300)
    
    def search(self, username: str) -> Dict[str, Any]:
        # Check installed
        if not self.runner.check_tool_installed("sherlock"):
            return {"error": "Sherlock not installed"}
        
        # Run tool
        result = self.runner.run(
            "sherlock",
            ["sherlock", username, "--json"],
            capture_output=True
        )
        
        # Parse output
        return parse_json_output(result.stdout, "sherlock")
```

### Correlation Logic

Smart workflows that **connect the dots**:

```python
def correlate_employee_to_attack_surface(username):
    # 1. Find social profiles
    profiles = run_sherlock(username)
    
    # 2. If GitHub found, scan repos
    if "GitHub" in profiles:
        secrets = run_trufflehog(github_url)
    
    # 3. If LinkedIn found, extract company
    if "LinkedIn" in profiles:
        company = extract_company(linkedin_url)
        
        # 4. Enumerate company infrastructure
        subdomains = run_subfinder(company_domain)
        live_hosts = run_httpx(subdomains)
    
    # 5. Combine into attack surface
    return generate_report(profiles, secrets, subdomains, live_hosts)
```

---

## Development Roadmap

### Phase 1: OSINT Module (CURRENT)
- [x] Username enumeration (Sherlock/Maigret)
- [x] Email gathering (holehe, theHarvester)
- [x] Domain reconnaissance (Subfinder, Amass)
- [ ] GitHub secret scanning (truffleHog integration)
- [ ] LinkedIn profile extraction

### Phase 2: Vulnerability Scanning (IN PROGRESS)
- [x] JWT analysis and vulnerability detection
- [x] API endpoint discovery (FFuf, Kiterunner)
- [x] Business logic testing (price, workflow, IDOR)
- [ ] GraphQL security testing
- [ ] SSRF vulnerability detection

### Phase 3: Correlation Engine (IN PROGRESS)
- [x] Employee → Infrastructure correlation
- [x] Email → Infrastructure correlation
- [x] JWT → Infrastructure correlation
- [x] Attack chain generation
- [ ] Risk scoring
- [ ] Automated exploitation suggestions

### Phase 4: Advanced Features (FUTURE)
- [ ] Web UI for results visualization
- [ ] Collaborative workspace
- [ ] Custom correlation rules
- [ ] Machine learning for pattern detection
- [ ] Integration with Slack/Teams
- [ ] Automated scheduled scans

---

## Contributing

Contributions welcome! Areas:
- New tool wrappers (GSRCs, Censys, etc.)
- Enhanced correlation logic
- New scanning tests
- CLI improvements
- Documentation

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## Legal Notice

This tool is for **authorized security testing only**. Only use on systems you own or have explicit written permission to test. Unauthorized access to computer systems is illegal.

---

## License

MIT License - See LICENSE file

---

## FAQ

**Q: Do I need to install all the tools?**
A: No, install only what you need. CM-Engine gracefully handles missing tools.

**Q: Can I use this without external tools?**
A: The custom business logic tests work without external tools. For OSINT/scanning, you'll want external tools installed.

**Q: How is this different from using tools directly?**
A: CM-Engine adds correlation - connecting findings across multiple tools to identify attack chains you'd miss using tools individually.

**Q: Can I customize correlation rules?**
A: Yes, the correlation engine is designed to be extended. See `cm_engine/correlation/correlator.py`.

**Q: What's the roadmap?**
A: See Development Roadmap section above. Priorities: GitHub integration, GraphQL testing, risk scoring.
