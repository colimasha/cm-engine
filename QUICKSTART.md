# CM-Engine Quick Start Guide

## What You Have

A clean, modular Python framework for **orchestrating existing open-source security tools**. The vision is simple:

- Don't rebuild Sherlock, Amass, or FFuf
- Use them together intelligently
- Correlate findings automatically
- Generate actionable attack chains

---

## Installation (5 minutes)

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Install in development mode
pip install -e .

# 3. Test the CLI
cm-engine --help
```

### Optional: Install External Tools

For full functionality, install the tools you want to use:

```bash
# OSINT Tools
pip install sherlock-project maigret holehe

# Subdomain discovery (requires Go)
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest

# Fuzzing
go install -v github.com/ffuf/ffuf@latest
```

---

## Project Structure

```
cm_engine/
├── osint/           # Reconnaissance modules
│   ├── username_enum.py   # Sherlock/Maigret wrapper
│   ├── email_intel.py     # holehe/theHarvester wrapper
│   └── domain_recon.py    # Subfinder/Amass wrapper
│
├── scanning/        # Vulnerability testing
│   ├── jwt_scanner.py     # JWT analysis
│   ├── api_scanner.py     # API endpoint discovery
│   └── business_logic.py  # Custom tests
│
├── correlation/     # Intelligence correlation
│   └── correlator.py      # Connect findings
│
├── utils/           # Shared utilities
│   ├── tool_runner.py     # Execute external tools
│   ├── parsers.py         # Parse tool outputs
│   └── config.py          # Configuration
│
└── cli/             # Click CLI framework
    └── commands/
        ├── recon.py       # OSINT commands
        ├── scan.py        # Scanning commands
        └── correlate.py   # Correlation commands
```

---

## First Test

Try these commands to verify setup:

```bash
# 1. Test CLI is working
cm-engine --help

# 2. Test OSINT module (no external tool needed)
# This will fail gracefully if Sherlock not installed
cm-engine recon user testuser

# 3. Check what the structure looks like
ls -la cm_engine/
```

---

## Key Concepts

### 1. Tool Wrappers
Each external tool (Sherlock, Subfinder, etc.) has a wrapper class that:
- Checks if tool is installed
- Runs it with correct arguments
- Parses its output to JSON
- Returns unified format

```python
# Example: Using Sherlock wrapper
sherlock = SherlockWrapper()
results = sherlock.search("john_doe")
# Returns: {"username": "john_doe", "platforms_found": {...}}
```

### 2. Orchestration
CLI commands orchestrate multiple tools in sequence:

```bash
# This command runs:
# 1. Subfinder to find subdomains
# 2. httpx to check which are alive
# 3. dnsx to resolve DNS records
cm-engine recon domain example.com --full
```

### 3. Correlation
The correlation engine connects findings:

```python
# This workflow:
# 1. Finds username's social profiles
# 2. Extracts company from LinkedIn
# 3. Enumerates company infrastructure
# 4. Maps attack surface
cm-engine correlate employee john_doe --check-company
```

---

## Next Steps for Development

### Phase 1: Verify Tool Wrappers Work
1. Install external tools you want
2. Test each wrapper individually
3. Fix any tool-specific issues

### Phase 2: Build Correlation Logic
1. Enhance `correlator.py` with more workflows
2. Add "smart" decision logic (if X found, then do Y)
3. Build attack chain detection

### Phase 3: Add Custom Scanners
1. Implement business logic tests (price manipulation, IDOR, etc.)
2. Integrate GraphQL security testing
3. Add SSRF detection

### Phase 4: Polish & Deployment
1. Add output formatting (HTML reports, etc.)
2. Create web UI for results
3. Package as Docker container
4. Add GitHub CI/CD

---

## Common Patterns

### Pattern 1: Add a New Tool Wrapper

```python
# In cm_engine/osint/domain_recon.py

class NewToolWrapper:
    def __init__(self):
        self.runner = ToolRunner(timeout=120)
    
    def scan(self, target: str):
        """Run the tool"""
        if not self.runner.check_tool_installed("newtool"):
            return {"error": "newtool not installed"}
        
        result = self.runner.run(
            "newtool",
            ["newtool", target, "--json"],
            capture_output=True
        )
        
        if result.success:
            return parse_json_output(result.stdout)
        else:
            return {"error": result.stderr}
```

### Pattern 2: Add a CLI Command

```python
# In cm_engine/cli/commands/recon.py

@recon.command()
@click.argument("target")
@click.option("--output", "-o", type=click.File("w"))
def newtool(target, output):
    """Description of what this command does"""
    click.echo(f"🔍 Scanning: {target}")
    
    wrapper = NewToolWrapper()
    result = wrapper.scan(target)
    
    if output:
        output.write(json.dumps(result, indent=2))
    else:
        click.echo(json.dumps(result, indent=2))
```

### Pattern 3: Add Correlation Logic

```python
# In cm_engine/correlation/correlator.py

def correlate_new_finding(self, finding: str):
    """New correlation workflow"""
    # Step 1: Get initial data
    data = get_data(finding)
    
    # Step 2: If certain condition, trigger next step
    if data.get("key"):
        # Step 3: Correlate to infrastructure
        infrastructure = self.domain_recon.enumerate(data["domain"])
    
    return {
        "finding": finding,
        "correlated_data": data,
        "infrastructure": infrastructure
    }
```

---

## Configuration

Copy `cm-engine.example.yaml` to `cm-engine.yaml` or `~/.cm-engine/config.yaml`:

```yaml
tools:
  sherlock:
    enabled: true
    timeout: 300
  
  subfinder:
    enabled: true
    timeout: 120
```

This allows users to:
- Enable/disable tools
- Set custom timeouts
- Provide custom wordlists
- Store API keys

---

## Common Issues & Solutions

### Issue: "Tool not found"
```
Error: sherlock executable not found in PATH
```
**Solution:** Install the tool or disable it in config

### Issue: Timeout errors
```
Error: Tool timed out after 300s
```
**Solution:** Increase timeout in `cm-engine.yaml` or CLI option

### Issue: Import errors
```
ModuleNotFoundError: No module named 'cm_engine'
```
**Solution:** Install in development mode:
```bash
pip install -e .
```

---

## Testing

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=cm_engine tests/

# Run specific test
pytest tests/test_scanners.py::test_jwt_scanner
```

The test structure mirrors the module structure for clarity.

---

## Next Session Checklist

- [ ] Install external tools you want to use
- [ ] Test tool wrappers individually
- [ ] Write tests for each wrapper
- [ ] Enhance correlation logic
- [ ] Add new CLI commands
- [ ] Create example reports

---

## Key Files to Understand

1. **[cm_engine/utils/tool_runner.py](cm_engine/utils/tool_runner.py)** - How tools are executed
2. **[cm_engine/osint/](cm_engine/osint/)** - All OSINT wrappers
3. **[cm_engine/scanning/](cm_engine/scanning/)** - All scanning modules
4. **[cm_engine/correlation/correlator.py](cm_engine/correlation/correlator.py)** - Intelligence correlation
5. **[cm_engine/cli/commands/](cm_engine/cli/commands/)** - CLI interfaces

---

## Philosophy Reminder

> "Don't rebuild Sherlock, Amass, or FFuf. They work great. Your job is making them work together intelligently and correlating their findings automatically."

The value-add is:
- ✅ Tool orchestration
- ✅ Output correlation
- ✅ Automated workflows
- ✅ Attack chain generation
- ✅ Clean CLI interface

Not:
- ❌ Reimplementing tools
- ❌ Rebuilding scanners
- ❌ Creating yet another OSINT library

---

## Questions?

Refer to [ARCHITECTURE.md](ARCHITECTURE.md) for comprehensive documentation and examples.
