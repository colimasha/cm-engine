# CM-Engine Quick Reference Card

## 🚀 Installation Status: ✅ COMPLETE

```
Python: 3.14.2
Virtual Environment: .venv/
Dependencies: ✅ Installed
CLI: ✅ Ready to Use
```

---

## 🎯 Quick Commands

### In PowerShell

```powershell
# Get help
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe --help

# Search username
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe recon user john_doe

# Enumerate domain
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe recon domain example.com --full

# Analyze JWT
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe scan jwt <token>
```

### Shorter Alias (Save This)

Add this to your PowerShell profile (`$PROFILE`):

```powershell
function cm-engine {
    & "C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe" @args
}
```

Then use simply:

```powershell
cm-engine --help
cm-engine recon user john_doe
cm-engine scan jwt <token>
```

---

## 📖 Start Here

1. Read: [INSTALLATION_COMPLETE.md](INSTALLATION_COMPLETE.md)
2. Read: [QUICKSTART.md](QUICKSTART.md)
3. Read: [ARCHITECTURE.md](ARCHITECTURE.md)
4. Reference: [API_REFERENCE.md](API_REFERENCE.md)

---

## 🔌 Add External Tools (Optional)

```powershell
# Username search (300+ platforms)
pip install sherlock-project maigret

# Email intelligence
pip install holehe

# Other tools: Download from GitHub releases
# - subfinder (subdomain discovery)
# - ffuf (API fuzzing)
# - jwt_tool (JWT analysis)
```

---

## 🐍 Use in Python Code

```python
from cm_engine.osint import UsernameRecon
from cm_engine.correlation import Correlator

# Find and correlate
recon = UsernameRecon()
profiles = recon.search("john_doe")

correlator = Correlator()
attack_surface = correlator.correlate_employee_to_attack_surface("john_doe")
```

---

## 📝 Project Structure

```
cm-engine/
├── cm_engine/              ← Main package
│   ├── osint/              ← OSINT modules
│   ├── scanning/           ← Scanning modules
│   ├── correlation/        ← Correlation engine
│   ├── utils/              ← Utilities
│   └── cli/                ← CLI commands
├── requirements.txt        ← Dependencies
├── setup.py                ← Package config
└── [documentation files]   ← Guides & refs
```

---

## ✨ Next Steps

- [ ] Read INSTALLATION_COMPLETE.md
- [ ] Try a recon command
- [ ] Install external tools you want
- [ ] Read ARCHITECTURE.md
- [ ] Try the API in Python
- [ ] Extend with custom tools

---

## 📞 Support

- **Quick help:** `cm-engine --help`
- **Command help:** `cm-engine recon --help`
- **API docs:** [API_REFERENCE.md](API_REFERENCE.md)
- **Architecture:** [ARCHITECTURE.md](ARCHITECTURE.md)
- **Development:** [DEVELOPMENT.md](DEVELOPMENT.md)

---

**Status: Ready to Use! 🎉**
