# ✅ CM-Engine Installation Complete!

## 📦 What Just Happened

Your Python environment has been configured and all dependencies are installed!

```
✅ Python 3.14.2 virtual environment created at: .venv/
✅ All dependencies installed (click, pyyaml, httpx, pytest, etc.)
✅ cm-engine CLI registered and ready to use
✅ Package installed in development mode
```

---

## 🚀 How to Use

### PowerShell (Current Terminal)

Use the full path to the CLI:

```powershell
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe --help
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe recon user john_doe
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe scan jwt <token>
```

### Command Prompt (cmd.exe)

Use the batch file we created:

```cmd
cd c:\Users\admin\Documents\projects\cm-engine
cm-engine.bat --help
cm-engine.bat recon user john_doe
```

### Simpler - Add to PATH (Optional)

To use `cm-engine` directly from any directory:

1. **Windows:** Add `C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts` to your System PATH
2. Then use: `cm-engine --help` from anywhere

---

## 📋 Available Commands

### OSINT & Reconnaissance

```powershell
# Search for username across platforms
cm-engine.exe recon user john_doe

# Enumerate domain (requires Subfinder/Amass installed)
cm-engine.exe recon domain example.com
cm-engine.exe recon domain example.com --full

# Check email registrations
cm-engine.exe recon email user@example.com
cm-engine.exe recon email user@example.com --check-breaches

# Find emails for a domain
cm-engine.exe recon emails-domain example.com
```

### Vulnerability Scanning

```powershell
# Analyze JWT token
cm-engine.exe scan jwt <token>
cm-engine.exe scan jwt <token> --test-secret

# Scan API endpoints
cm-engine.exe scan api https://api.example.com
cm-engine.exe scan api https://api.example.com -w wordlist.txt

# Test business logic
cm-engine.exe scan business-logic https://target.com

# Fuzz for endpoints
cm-engine.exe scan endpoints https://target.com -w wordlist.txt
```

### Intelligence Correlation

```powershell
# Employee investigation
cm-engine.exe correlate employee john_doe --check-company

# Email investigation
cm-engine.exe correlate email user@example.com

# JWT analysis
cm-engine.exe correlate jwt <token> --company-domain example.com

# Generate attack chains
cm-engine.exe correlate chains findings.json
```

---

## 🎯 What to Do Next

### 1. Read the Documentation

Start with these in order:

1. **[00_START_HERE.md](00_START_HERE.md)** - Overview (2 min)
2. **[QUICKSTART.md](QUICKSTART.md)** - Quick setup guide (5 min)
3. **[ARCHITECTURE.md](ARCHITECTURE.md)** - Understanding the design (20 min)

### 2. Install Optional External Tools

To use the full OSINT capabilities, install these tools:

```powershell
# Username search
pip install sherlock-project
pip install maigret

# Email intelligence
pip install holehe

# Subdomain enumeration (requires Go)
# Download from: https://github.com/projectdiscovery/subfinder/releases
# or install with: go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest

# API fuzzing
# Download from: https://github.com/ffuf/ffuf/releases

# JWT analysis
# Download from: https://github.com/ticarpi/jwt_tool
```

### 3. Try Some Commands

```powershell
# These will work even without external tools installed
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe recon user john_doe
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe scan jwt eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

---

## 📂 Using CM-Engine in Your Python Code

```python
from cm_engine.osint import UsernameRecon, DomainRecon
from cm_engine.scanning import JWTScanner, APIScanner
from cm_engine.correlation import Correlator

# Find username
recon = UsernameRecon()
result = recon.search("john_doe")

# Correlate findings
correlator = Correlator()
attack_surface = correlator.correlate_employee_to_attack_surface("john_doe")

# Analyze JWT
scanner = JWTScanner()
jwt_analysis = scanner.analyze_token(token)
```

See [API_REFERENCE.md](API_REFERENCE.md) for full Python API documentation.

---

## 🔧 Extending CM-Engine

To add new tools or features:

1. Read [DEVELOPMENT.md](DEVELOPMENT.md) for patterns
2. See examples in `cm_engine/osint/` for how tool wrappers work
3. Follow the same patterns to add your own

---

## 🆘 Troubleshooting

### "Tool not found" errors

This is normal if you haven't installed the external tools. The system gracefully handles missing tools.

To use Sherlock/Maigret for username search:
```powershell
pip install sherlock-project
pip install maigret
```

To use Subfinder/Amass for domain enumeration:
- Download from GitHub releases or install with Go
- See [DEVELOPMENT.md](DEVELOPMENT.md) for detailed instructions

### Import errors in Python

If you see import errors, reinstall the package:

```powershell
cd c:\Users\admin\Documents\projects\cm-engine
.venv\Scripts\python.exe -m pip install -e .
```

### Can't find cm-engine command

Use the full path instead:

```powershell
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe --help
```

Or use the batch file:

```cmd
C:\Users\admin\Documents\projects\cm-engine\cm-engine.bat --help
```

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| [00_START_HERE.md](00_START_HERE.md) | Project overview |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute setup guide |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Complete architecture |
| [API_REFERENCE.md](API_REFERENCE.md) | Python API docs |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Extension guide |
| [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) | File organization |
| [PROJECT_INDEX.md](PROJECT_INDEX.md) | Documentation index |

---

## ✨ You're All Set!

Everything is installed and ready to use. Start exploring with:

```powershell
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe --help
```

Or read [QUICKSTART.md](QUICKSTART.md) for guided examples.

Happy hacking! 🚀
