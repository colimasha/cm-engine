# CM-Engine: Complete Project Structure

## 📁 File Listing

```
cm-engine/
│
├── 📄 README.md                          # Main project README
├── 📄 QUICKSTART.md                      # 5-minute setup guide ⭐ START HERE
├── 📄 ARCHITECTURE.md                    # Comprehensive architecture guide
├── 📄 API_REFERENCE.md                   # Python API reference
├── 📄 DEVELOPMENT.md                     # Development guide for extending
├── 📄 MIGRATION.md                       # Notes on project restructuring
├── 📄 PROJECT_SETUP_COMPLETE.md          # This setup summary
├── 📄 CONTRIBUTING.md                    # Contribution guidelines
│
├── 📄 setup.py                           # Package configuration
├── 📄 requirements.txt                   # Python dependencies
├── 📄 cm-engine.example.yaml             # Example configuration file
├── 📄 docker-compose.yml                 # Docker setup (if needed)
│
├── 🐍 cm_engine.py                       # Legacy monolithic code (reference)
│
├── 📦 cm_engine/                         # Main package (NEW STRUCTURE)
│   │
│   ├── __init__.py                       # Package entry point
│   │
│   ├── 🔍 osint/                        # Reconnaissance modules
│   │   ├── __init__.py
│   │   ├── username_enum.py             # Sherlock + Maigret wrappers
│   │   ├── email_intel.py               # holehe + h8mail + theHarvester
│   │   └── domain_recon.py              # Subfinder + Amass + httpx + dnsx
│   │
│   ├── 🔐 scanning/                     # Vulnerability scanning
│   │   ├── __init__.py
│   │   ├── jwt_scanner.py               # JWT analysis + jwt_tool
│   │   ├── api_scanner.py               # FFuf + Kiterunner + business logic
│   │   └── business_logic.py            # Custom business logic tests
│   │
│   ├── 🔗 correlation/                  # Intelligence correlation
│   │   ├── __init__.py
│   │   └── correlator.py                # Connect OSINT + scanning findings
│   │
│   ├── 🛠️ utils/                        # Shared utilities
│   │   ├── __init__.py
│   │   ├── tool_runner.py               # Execute external tools safely
│   │   ├── parsers.py                   # Parse tool outputs
│   │   └── config.py                    # Configuration management
│   │
│   └── 💻 cli/                          # Click CLI framework
│       ├── __init__.py                  # Main CLI entry point
│       └── commands/
│           ├── __init__.py
│           ├── recon.py                 # OSINT commands
│           ├── scan.py                  # Scanning commands
│           └── correlate.py             # Correlation commands
│
├── 🧪 tests/                            # Test suite
│   └── test_scanners.py                 # Existing tests
│
└── 📚 docs/                             # (Optional) Additional docs
```

---

## 📊 Module Breakdown

### OSINT Module (`cm_engine/osint/`)
**Purpose**: Reconnaissance and open-source intelligence gathering

```
UsernameRecon (orchestrator)
├── SherlockWrapper      - Search 300+ platforms
├── MaigetWrapper       - Better maintained alternative
└── search()            - Smart tool selection

EmailRecon (orchestrator)
├── HoleheWrapper       - Email on 120+ sites
├── H8mailWrapper       - Breach data
├── TheHarvesterWrapper - Email harvesting
└── check_email()       - Comprehensive email check

DomainRecon (orchestrator)
├── SubfinderWrapper    - Fast subdomain discovery
├── AmassWrapper        - Comprehensive enumeration
├── HttpxWrapper        - Check live hosts
├── DnsxWrapper         - DNS resolution
└── full_recon()        - Complete domain assessment
```

### Scanning Module (`cm_engine/scanning/`)
**Purpose**: Vulnerability discovery and testing

```
JWTScanner
├── analyze_token()     - Structure + vulnerabilities
├── test_secret()       - Brute-force weak secrets
└── _check_vulnerabilities() - Detect common issues

APIScanner
├── FfufWrapper         - Web fuzzing
├── KiterunnerWrapper   - API endpoint discovery
├── discover_endpoints() - Find all endpoints
└── test_common_vulns() - Standard API tests

BusinessLogicTester
├── test_price_manipulation()
├── test_workflow_bypass()
├── test_idor()
└── run_all_tests() - Execute all tests
```

### Correlation Module (`cm_engine/correlation/`)
**Purpose**: Connect OSINT and scanning findings

```
Correlator
├── correlate_employee_to_attack_surface()
├── correlate_email_to_infrastructure()
├── correlate_leaked_jwt()
├── generate_attack_chain() - Identify attack paths
└── create_report()        - Format findings
```

### Utils Module (`cm_engine/utils/`)
**Purpose**: Shared utilities and helpers

```
ToolRunner
├── run()                  - Execute any external tool
├── check_tool_installed() - Verify tool availability
└── ToolResult dataclass   - Standardized result format

Parsers
├── parse_json_output()    - Parse JSON
├── parse_csv_output()     - Parse CSV
├── parse_newline_output() - Parse line-separated
└── merge_results()        - Deduplicate findings

Config
├── load from file or defaults
├── get()              - Get config value
├── get_tool_config()  - Get tool-specific config
└── save()             - Persist configuration
```

### CLI Module (`cm_engine/cli/`)
**Purpose**: Command-line interface

```
main() - Click group
├── recon
│   ├── user <username>
│   ├── domain <domain>
│   ├── email <email>
│   └── emails-domain <domain>
├── scan
│   ├── jwt <token>
│   ├── api <url>
│   ├── endpoints <url>
│   └── business-logic <url>
└── correlate
    ├── employee <username>
    ├── email <email>
    ├── jwt <token>
    └── chains <findings.json>
```

---

## 🚀 How to Use

### 1. Installation
```bash
cd cm-engine
pip install -r requirements.txt
pip install -e .
```

### 2. Verify Setup
```bash
cm-engine --help
```

### 3. Install External Tools (Optional)
```bash
pip install sherlock-project maigret holehe
go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install github.com/ffuf/ffuf@latest
```

### 4. Start Using
```bash
# Find username
cm-engine recon user john_doe

# Enumerate domain
cm-engine recon domain example.com --full

# Analyze JWT
cm-engine scan jwt <token>

# Correlate findings
cm-engine correlate employee john_doe --check-company
```

---

## 📖 Documentation Index

| Document | Purpose | When to Read |
|----------|---------|--------------|
| [QUICKSTART.md](QUICKSTART.md) | Quick setup & examples | First - 5 minutes |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Detailed guide with examples | Understanding design |
| [API_REFERENCE.md](API_REFERENCE.md) | Python API documentation | Using modules in code |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Extending the project | Adding features |
| [MIGRATION.md](MIGRATION.md) | Project restructuring notes | Understanding changes |
| [PROJECT_SETUP_COMPLETE.md](PROJECT_SETUP_COMPLETE.md) | This setup summary | Overview & summary |

---

## 🎯 Key Features

✅ **OSINT Integration**
- Sherlock/Maigret for username search
- Email gathering (holehe, theHarvester, h8mail)
- Subdomain enumeration (Subfinder, Amass)
- DNS resolution and live host detection

✅ **Vulnerability Scanning**
- JWT analysis with automatic vulnerability detection
- API endpoint discovery (FFuf, Kiterunner)
- Business logic testing (price, IDOR, workflow)
- Custom test cases

✅ **Intelligence Correlation**
- Employee → Infrastructure mapping
- Email → Vulnerability chains
- JWT → Attack surface
- Automated attack chain generation

✅ **Clean CLI Interface**
- Modular command structure
- JSON output for automation
- File output support
- Verbose logging option

✅ **Production Ready**
- Error handling for missing tools
- Configuration management
- Timeout protection
- Comprehensive logging

---

## 🧠 Philosophy

**Don't rebuild existing tools. Use them together intelligently.**

The value CM-Engine adds:
1. ✅ Tool orchestration
2. ✅ Output correlation
3. ✅ Workflow automation
4. ✅ Attack chain generation
5. ✅ Clean CLI interface

Not:
- ❌ Reimplementing Sherlock
- ❌ Rebuilding Amass
- ❌ Creating another FFuf
- ❌ Duplicating existing functionality

---

## 📈 Development Roadmap

### ✅ Complete (Current)
- Core package structure
- OSINT module with tool wrappers
- Scanning module with custom tests
- Correlation engine (basic workflows)
- CLI framework with commands
- Configuration management
- Utility functions

### 🔄 In Progress
- GitHub integration (truffleHog)
- GraphQL security testing
- Enhanced attack chain logic
- More business logic tests

### 🚀 Planned
- Web UI for visualization
- REST API
- Database persistence
- Plugin system
- Risk scoring
- Automated exploitation

---

## 🔧 Common Tasks

### Add a New Tool Wrapper
See [DEVELOPMENT.md](DEVELOPMENT.md) - "Adding a New Tool Wrapper"

### Add a CLI Command
See [DEVELOPMENT.md](DEVELOPMENT.md) - "Adding a CLI Command"

### Add Correlation Logic
See [DEVELOPMENT.md](DEVELOPMENT.md) - "Adding Correlation Logic"

### Create Custom Scanner
See [DEVELOPMENT.md](DEVELOPMENT.md) - "Adding Custom Scanners"

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=cm_engine tests/

# Run specific test
pytest tests/test_scanners.py::test_jwt_analyzer
```

---

## 📝 File Statistics

```
Language     Files  Lines of Code
Python       20     ~3,500
YAML         2      ~100
Markdown     7      ~2,500
TOTAL        29     ~6,100
```

---

## 🎓 Learning Path

1. **Start Here**: [QUICKSTART.md](QUICKSTART.md) (5 min)
2. **Understand Design**: [ARCHITECTURE.md](ARCHITECTURE.md) (20 min)
3. **Try Commands**: Run `cm-engine recon user john_doe` (5 min)
4. **Read API**: [API_REFERENCE.md](API_REFERENCE.md) (15 min)
5. **Extend It**: [DEVELOPMENT.md](DEVELOPMENT.md) (30 min)

---

## 🆘 Troubleshooting

**Q: "Tool not found" error**
- A: Install the external tool or disable in config

**Q: Import errors**
- A: Run `pip install -e .` in project root

**Q: Want to add a tool?**
- A: See [DEVELOPMENT.md](DEVELOPMENT.md)

**Q: Want to customize?**
- A: Everything is in Python, easy to modify

---

## ✨ Ready to Go!

You have a **production-ready security research framework** that:
- 🔍 Performs comprehensive OSINT
- 🔐 Discovers vulnerabilities
- 🔗 Correlates findings automatically
- 🎯 Generates attack chains
- 🛠️ Integrates existing tools seamlessly

**Next step**: Follow [QUICKSTART.md](QUICKSTART.md) to get started! 🚀
