# CM-Engine Development Guide

Guide for extending and customizing CM-Engine.

---

## Adding a New Tool Wrapper

### Step 1: Create the Wrapper Class

Create in the appropriate module based on what it does:

```python
# In cm_engine/osint/domain_recon.py (for OSINT tool)
# or cm_engine/scanning/api_scanner.py (for scanning tool)

import logging
from typing import Dict, Any
from cm_engine.utils.tool_runner import ToolRunner
from cm_engine.utils.parsers import parse_json_output

logger = logging.getLogger(__name__)

class NewToolWrapper:
    """Wrapper for NewTool integration"""
    
    def __init__(self):
        self.runner = ToolRunner(timeout=120)
    
    def scan(self, target: str, **options) -> Dict[str, Any]:
        """
        Brief description
        
        Args:
            target: What to scan
            **options: Additional options
            
        Returns:
            Results dict with findings
        """
        logger.info(f"Running NewTool on: {target}")
        
        # 1. Check if tool installed
        if not self.runner.check_tool_installed("newtool"):
            logger.warning("NewTool not installed")
            return {"error": "NewTool not installed"}
        
        # 2. Build command
        command = ["newtool", target, "--json"]
        if options.get("aggressive"):
            command.append("--aggressive")
        
        # 3. Execute
        result = self.runner.run(
            "newtool",
            command,
            capture_output=True
        )
        
        # 4. Parse output
        if result.success:
            data = parse_json_output(result.stdout, "newtool")
            return {
                "tool": "newtool",
                "target": target,
                "findings": data,
                "count": len(data) if isinstance(data, list) else 1
            }
        else:
            logger.error(f"NewTool failed: {result.stderr}")
            return {
                "error": result.stderr,
                "tool": "newtool",
                "target": target
            }
```

### Step 2: Add to Module's `__init__.py`

```python
# In cm_engine/osint/__init__.py

from cm_engine.osint.domain_recon import NewToolWrapper

__all__ = ["SherlockWrapper", "UsernameRecon", "NewToolWrapper"]
```

### Step 3: Create Orchestrator (Optional)

If multiple tools do similar things:

```python
class DomainReconWithNewTool:
    def __init__(self):
        self.newtool = NewToolWrapper()
        self.subfinder = SubfinderWrapper()
    
    def comprehensive_scan(self, domain: str) -> Dict[str, Any]:
        """Use multiple tools"""
        results = {}
        
        # Run all tools
        results["newtool"] = self.newtool.scan(domain)
        results["subfinder"] = self.subfinder.enumerate(domain)
        
        # Merge and deduplicate
        from cm_engine.utils.parsers import merge_results
        all_findings = (
            results["newtool"].get("findings", []) +
            results["subfinder"].get("subdomains", [])
        )
        results["merged"] = merge_results(all_findings, dedup_key="name")
        
        return results
```

---

## Adding a CLI Command

### Step 1: Add Command Function

```python
# In cm_engine/cli/commands/recon.py

import click
import json
from cm_engine.osint.domain_recon import NewToolWrapper

@recon.command()
@click.argument("target")
@click.option("--aggressive", is_flag=True, help="Aggressive scanning")
@click.option("--output", "-o", type=click.File("w"), help="Output file")
@click.option("--timeout", type=int, default=120, help="Tool timeout")
def newtool(target, aggressive, output, timeout):
    """Description of what this command does
    
    Example:
        cm-engine recon newtool example.com
        cm-engine recon newtool example.com --aggressive
    """
    click.echo(f"🔍 Scanning with NewTool: {target}")
    
    wrapper = NewToolWrapper()
    wrapper.runner.timeout = timeout
    result = wrapper.scan(target, aggressive=aggressive)
    
    # Format output
    output_text = json.dumps(result, indent=2)
    
    if output:
        output.write(output_text)
        click.echo(f"✅ Results saved to {output.name}")
    else:
        click.echo(output_text)
```

### Step 2: Test the Command

```bash
# Build and test
pip install -e .
cm-engine recon newtool example.com --help
cm-engine recon newtool example.com
```

---

## Adding Correlation Logic

### Step 1: Add Method to Correlator

```python
# In cm_engine/correlation/correlator.py

def correlate_with_newtool(self, target: str) -> Dict[str, Any]:
    """
    New correlation workflow
    
    Workflow:
    1. Get initial data
    2. If condition met, trigger next step
    3. Combine findings
    """
    logger.info(f"Correlating with NewTool: {target}")
    
    report = {
        "target": target,
        "workflow": "newtool_correlation"
    }
    
    # Step 1: Run NewTool
    from cm_engine.osint.domain_recon import NewToolWrapper
    newtool = NewToolWrapper()
    findings = newtool.scan(target)
    report["newtool_findings"] = findings
    
    # Step 2: If certain finding, correlate further
    if findings.get("something_important"):
        # Do more reconnaissance
        domain_recon = DomainRecon()
        infrastructure = domain_recon.enumerate_subdomains(target)
        report["infrastructure"] = infrastructure
    
    # Step 3: Identify attack vectors
    report["attack_vectors"] = self._identify_vectors(findings)
    
    return report

def _identify_vectors(self, findings: Dict) -> List[str]:
    """Identify potential attack vectors from findings"""
    vectors = []
    
    if findings.get("exposed_api"):
        vectors.append("API endpoint discovery")
    if findings.get("weak_auth"):
        vectors.append("Authentication bypass")
    
    return vectors
```

### Step 2: Add CLI Command

```python
# In cm_engine/cli/commands/correlate.py

@correlate.command()
@click.argument("target")
@click.option("--output", "-o", type=click.File("w"))
def newtool(target, output):
    """Correlate findings using NewTool"""
    click.echo(f"🔗 Correlating: {target}")
    
    correlator = Correlator()
    result = correlator.correlate_with_newtool(target)
    
    report = correlator.create_report(result)
    click.echo(report)
    
    if output:
        output.write(json.dumps(result, indent=2))
```

---

## Adding Custom Scanners

### Step 1: Create Scanner Class

```python
# In cm_engine/scanning/custom_scanner.py

import logging
import httpx
from typing import Dict, Any

logger = logging.getLogger(__name__)

class CustomVulnerabilityScanner:
    """Custom vulnerability tests for your needs"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.Client()
    
    def test_custom_vulnerability(self, endpoint: str) -> Dict[str, Any]:
        """Test for a specific vulnerability
        
        Args:
            endpoint: Endpoint to test
            
        Returns:
            Test result with vulnerability details
        """
        logger.info(f"Testing custom vulnerability: {endpoint}")
        
        result = {
            "test": "Custom Vulnerability",
            "endpoint": endpoint,
            "vulnerable": False,
            "findings": []
        }
        
        try:
            # Custom test logic here
            response = self.client.get(f"{self.base_url}{endpoint}")
            
            # Check response for vulnerability indicators
            if "vulnerable_pattern" in response.text:
                result["vulnerable"] = True
                result["findings"].append({
                    "type": "Custom Issue",
                    "severity": "HIGH",
                    "evidence": "vulnerable_pattern found"
                })
        
        except Exception as e:
            logger.error(f"Error testing {endpoint}: {e}")
            result["error"] = str(e)
        
        return result
```

### Step 2: Integrate with Scanning Module

```python
# In cm_engine/scanning/__init__.py

from cm_engine.scanning.custom_scanner import CustomVulnerabilityScanner

__all__ = ["JWTScanner", "APIScanner", "BusinessLogicTester", "CustomVulnerabilityScanner"]
```

### Step 3: Add CLI Command

```python
# In cm_engine/cli/commands/scan.py

@scan.command()
@click.argument("url")
@click.argument("endpoint")
@click.option("--output", "-o", type=click.File("w"))
def custom(url, endpoint, output):
    """Test for custom vulnerabilities"""
    click.echo(f"🔍 Testing custom vulnerability: {endpoint}")
    
    from cm_engine.scanning.custom_scanner import CustomVulnerabilityScanner
    scanner = CustomVulnerabilityScanner(url)
    result = scanner.test_custom_vulnerability(endpoint)
    
    output_text = json.dumps(result, indent=2)
    if output:
        output.write(output_text)
    else:
        click.echo(output_text)
```

---

## Best Practices

### 1. Logging
```python
import logging
logger = logging.getLogger(__name__)

logger.debug("Debug info")
logger.info("General info")
logger.warning("Warnings")
logger.error("Errors")
```

### 2. Error Handling
```python
try:
    result = self.runner.run(...)
    if not result.success:
        logger.error(f"Tool failed: {result.stderr}")
        return {"error": result.stderr}
except subprocess.TimeoutExpired:
    return {"error": "Tool timed out"}
except FileNotFoundError:
    return {"error": "Tool not found in PATH"}
except Exception as e:
    return {"error": str(e)}
```

### 3. Type Hints
```python
def scan(self, target: str, aggressive: bool = False) -> Dict[str, Any]:
    """Proper type hints for IDE support"""
    pass
```

### 4. Docstrings
```python
def method(self, param: str) -> Dict[str, Any]:
    """
    What this does
    
    Args:
        param: Description
        
    Returns:
        What it returns with example structure
        
    Example:
        result = obj.method("value")
        assert result["key"] == "value"
    """
    pass
```

### 5. Configuration Support
```python
from cm_engine.utils import Config

config = Config()
tool_config = config.get_tool_config("mytool")

if tool_config.enabled:
    # Run tool with config settings
    runner = ToolRunner(timeout=tool_config.timeout)
```

---

## Testing

### Unit Test Template

```python
# In tests/test_new_tool.py

import pytest
from cm_engine.osint.domain_recon import NewToolWrapper

@pytest.fixture
def wrapper():
    return NewToolWrapper()

def test_wrapper_missing_tool(wrapper):
    """Test graceful handling when tool not installed"""
    result = wrapper.scan("example.com")
    # Tool may not be installed, should not crash
    assert "error" in result or "findings" in result

def test_wrapper_with_valid_target(wrapper):
    """Test with valid target if tool is installed"""
    if not wrapper.runner.check_tool_installed("newtool"):
        pytest.skip("NewTool not installed")
    
    result = wrapper.scan("example.com")
    assert "error" not in result or result.get("findings") is not None

def test_command_help():
    """Test CLI command help"""
    from click.testing import CliRunner
    from cm_engine.cli.commands.recon import recon
    
    runner = CliRunner()
    result = runner.invoke(recon, ["newtool", "--help"])
    assert result.exit_code == 0
```

---

## Common Patterns

### Pattern: Multiple Tool Integration
```python
class MultiToolRecon:
    def __init__(self):
        self.tool1 = Tool1Wrapper()
        self.tool2 = Tool2Wrapper()
    
    def scan_all(self, target):
        results = {}
        
        # Run tools
        results["tool1"] = self.tool1.scan(target)
        results["tool2"] = self.tool2.scan(target)
        
        # Merge findings
        from cm_engine.utils.parsers import merge_results
        all_findings = (
            results["tool1"].get("findings", []) +
            results["tool2"].get("findings", [])
        )
        results["merged"] = merge_results(all_findings, dedup_key="host")
        
        return results
```

### Pattern: Tool Chaining
```python
# Run output of one tool into another
def chained_scan(self, target):
    # Step 1: Discover
    hosts = self.discover(target)
    
    # Step 2: For each host, scan
    results = []
    for host in hosts:
        result = self.scan(host)
        results.append(result)
    
    return results
```

---

## Documentation

When adding features:

1. **Update code docstrings** - Explain what and why
2. **Update [API_REFERENCE.md](API_REFERENCE.md)** - Show how to use
3. **Update [ARCHITECTURE.md](ARCHITECTURE.md)** - Explain design
4. **Add examples** - Show real usage
5. **Update [QUICKSTART.md](QUICKSTART.md)** - Add new commands

---

## Debugging

### Enable Verbose Logging
```bash
cm-engine --verbose recon user john_doe
```

### Direct Python Debugging
```python
import logging
logging.basicConfig(level=logging.DEBUG)

from cm_engine.osint import UsernameRecon
recon = UsernameRecon()
result = recon.search("john_doe")
```

### Test Tool Output
```python
from cm_engine.utils.tool_runner import ToolRunner

runner = ToolRunner()
result = runner.run("newtool", ["newtool", "--version"])
print(result.stdout)
print(result.stderr)
print(result.returncode)
```

---

## Publishing Changes

1. Test thoroughly
2. Add tests to `tests/`
3. Update documentation
4. Create pull request
5. Ensure CI passes

---

## Architecture Decisions

When extending, keep these principles:

- **No tool reimplementation** - Wrap existing tools
- **Graceful degradation** - Missing tools don't crash
- **Standardized output** - All results in JSON
- **Simple composition** - Easy to understand flow
- **Clean separation** - OSINT, Scanning, Correlation
- **User-friendly CLI** - Intuitive commands

---

For questions, refer to existing code in the modules. All classes follow the same patterns.
