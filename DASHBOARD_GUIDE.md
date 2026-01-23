# 🎨 CM-Engine Dashboard Guide

## Starting the Dashboard

### Method 1: Double-click Batch File (⭐ Easiest on Windows)
```
Open: run-dashboard.bat
```
The dashboard will automatically open in your browser.

### Method 2: PowerShell Command
```powershell
cd C:\Users\admin\Documents\projects\cm-engine
streamlit run frontend/app.py
```

### Method 3: From Project Root
```powershell
cd C:\Users\admin\Documents\projects\cm-engine
.venv\Scripts\activate
streamlit run frontend/app.py
```

---

## Dashboard Overview

Once running, you'll see the dashboard at **http://localhost:8501**

### 🎯 Tab Navigation

The dashboard has **4 main tabs**:

#### 1️⃣ OSINT Recon (🔍)
**Purpose**: Gather intelligence about targets using open-source tools

**Options**:
- **User Search**: Find a username across 300+ platforms
  - Tools: Sherlock, Maigret
  - Example: `john_doe`

- **Domain Recon**: Discover subdomains and active hosts
  - Tools: Subfinder, Amass, httpx, dnsx
  - Example: `example.com`
  - Option: Check "Full reconnaissance" for comprehensive scan

- **Email Intelligence**: Check if email exists on 120+ platforms
  - Tools: holehe, theHarvester, h8mail
  - Example: `john@example.com`

- **Email to Domain**: Find domain registrations from email
  - Tools: theHarvester
  - Example: `admin@company.com`

#### 2️⃣ Vulnerability Scan (🔐)
**Purpose**: Discover and analyze security vulnerabilities

**Options**:
- **JWT Analysis**: Analyze JWT tokens for weaknesses
  - Tools: jwt_tool
  - Input: Paste full JWT token
  - Detects: None algorithm, weak secrets, expired tokens, missing claims

- **API Scanning**: Test API endpoints for vulnerabilities
  - Tools: Custom tests for auth bypass, IDOR, SQLi
  - Input: API URL like `https://api.example.com`

- **API Endpoints**: Discover hidden API endpoints
  - Tools: FFuf, Kiterunner
  - Input: Domain name
  - Wordlist: common/extended/aggressive

- **Business Logic**: Test custom business logic vulnerabilities
  - Tests: IDOR, Price Manipulation, Workflow Bypass
  - Input: Target URL
  - Select specific tests to run

#### 3️⃣ Intelligence Correlation (🔗)
**Purpose**: Connect findings across multiple sources to identify attack chains

**Options**:
- **Employee Profile**: Map employee to company infrastructure
  - Input: Employee name, company name
  - Output: Infrastructure associated with person

- **Email Analysis**: Link email to discovered infrastructure
  - Input: Email address
  - Output: Registrations, domains, endpoints

- **JWT Analysis**: Extract data from JWT and correlate
  - Input: JWT token
  - Output: Claims analysis, associated emails, company mapping

- **Full Correlation**: Complete multi-source analysis
  - Input: Target domain
  - Output: Complete attack surface

- **Attack Chains**: Generate prioritized attack vectors
  - Input: Domain
  - Output: Exploitable vulnerability paths

#### 4️⃣ Reports (📊)
**Purpose**: View and manage assessment results

**Features**:
- View all generated reports
- Latest report metadata
- Quick actions:
  - 📂 View All Results - List all saved reports
  - 🗑️ Clear Results - Delete all reports
- Report types explained
- Statistics

---

## ⚙️ Sidebar Settings

### Available Options

**✅ Verbose Output**
- Enables detailed logging
- Shows all steps and intermediate results
- Useful for debugging

**✅ Export Results**
- Automatically saves results to JSON
- Files stored in `results/` directory
- Timestamped filenames
- Format: `{command}_{type}_{timestamp}.json`

**📚 Documentation Links**
- Quick Reference - Command cheatsheet
- Architecture - System design
- API Reference - Python API docs
- Development - Extension guide

---

## 🎯 Example Workflows

### Workflow 1: Profile an Employee (5 minutes)

1. Go to **Intelligence Correlation** tab
2. Select **Employee Profile**
3. Enter name: `John Smith`
4. Enter company: `Acme Corp`
5. Click **Correlate Intelligence**
6. View the infrastructure associated with the employee

### Workflow 2: Comprehensive Domain Assessment (15 minutes)

1. Go to **OSINT Recon** tab
2. Select **Domain Recon**
3. Enter domain: `example.com`
4. Check **Full reconnaissance**
5. Click **Start Reconnaissance**
6. Go to **Vulnerability Scan** tab
7. Select **API Endpoints**
8. Enter same domain
9. Click **Start Scanning**
10. Go to **Intelligence Correlation** tab
11. Select **Attack Chains**
12. Click **Correlate Intelligence**
13. View the complete attack surface

### Workflow 3: Analyze a JWT (3 minutes)

1. Copy a JWT token to clipboard
2. Go to **Vulnerability Scan** tab
3. Select **JWT Analysis**
4. Paste the JWT token
5. Click **Start Scanning**
6. View vulnerabilities
7. Go to **Intelligence Correlation** tab
8. Select **JWT Analysis**
9. Paste same token
10. Click **Correlate Intelligence**
11. See associated infrastructure

---

## 📊 Results Management

### Result Files Location
```
C:\Users\admin\Documents\projects\cm-engine\results\
```

### File Format
```
recon_user_20260123_143022.json
├── command: "recon"
├── type: "user"
├── timestamp: "2026-01-23_14:30:22"
└── data: {...}
```

### Viewing Results
- **In Dashboard**: Go to Reports tab → View All Results
- **In File Explorer**: Open `results/` folder
- **In Text Editor**: Open any `.json` file
- **In PowerShell**: `cat results/*.json | ConvertFrom-Json`

### Exporting Results
Enable **"Export Results"** in sidebar to automatically save:
- All reconnaissance results
- All scan results
- All correlation results

---

## 🔧 Advanced Tips

### Custom Timeouts
If commands take too long:
1. Edit `frontend/app.py`
2. Find: `timeout=30`
3. Change to: `timeout=60` or higher
4. Restart dashboard

### Bulk Operations
To run multiple commands:
1. Enable "Export Results"
2. Run each command in sequence
3. All results saved automatically
4. View all in Reports tab

### Integration with Python
```python
# Run dashboard via Python
import subprocess
subprocess.run([
    "streamlit", "run", 
    "C:\\path\\to\\frontend\\app.py"
])
```

### Command Line Alternative
If you prefer CLI:
```powershell
# Instead of dashboard, use CLI directly
C:\Users\admin\Documents\projects\cm-engine\.venv\Scripts\cm-engine.exe recon user john_doe
```

---

## ❓ FAQ

### Q: Dashboard won't start?
**A**: 
- Make sure `.venv` is configured: Run from project root
- Check Python version: `python --version` (should be 3.8+)
- Reinstall streamlit: `pip install --upgrade streamlit`

### Q: "CLI Environment Not Found"?
**A**:
- The dashboard can't find `.venv\Scripts\cm-engine.exe`
- Run from project root directory
- Or verify with: `ls .venv\Scripts\cm-engine.exe`

### Q: Results not saving?
**A**:
- Check "Export Results" is enabled in sidebar
- Verify `results/` folder exists
- Check file permissions
- Try: `mkdir results` from project root

### Q: Commands timing out?
**A**:
- Some reconnaissance takes time (30-120 seconds)
- Edit `frontend/app.py` and increase `timeout=30` to `timeout=120`
- Use Full Recon only when necessary

### Q: How do I stop the dashboard?
**A**:
- Press **Ctrl+C** in PowerShell
- Or close the browser tab and press Ctrl+C
- Batch file will show "Dashboard closed"

### Q: Can I run multiple instances?
**A**:
- Yes, on different ports:
```powershell
streamlit run frontend/app.py --server.port 8502
streamlit run frontend/app.py --server.port 8503
```

---

## 📈 Performance Notes

| Operation | Typical Time |
|-----------|-------------|
| Username search | 30-60 seconds |
| Domain recon (quick) | 10-30 seconds |
| Domain recon (full) | 60-300 seconds |
| Email intelligence | 15-45 seconds |
| JWT analysis | 2-5 seconds |
| API scanning | 30-90 seconds |
| Correlation | 5-30 seconds |
| Dashboard startup | 2-3 seconds |

---

## 🚀 Next Steps

1. **Start the dashboard**: Run `run-dashboard.bat` or `streamlit run frontend/app.py`
2. **Try a simple search**: OSINT Recon → User Search
3. **Install external tools**: See [INSTALLATION_COMPLETE.md](../INSTALLATION_COMPLETE.md)
4. **Run comprehensive scans**: Use full reconnaissance options
5. **Review attack chains**: Use Intelligence Correlation tab

---

## 📚 Additional Resources

- [Quick Reference](../QUICK_REFERENCE.md) - CLI command cheatsheet
- [Architecture](../ARCHITECTURE.md) - Understand the system design
- [API Reference](../API_REFERENCE.md) - Python code examples
- [Development](../DEVELOPMENT.md) - Extend the system
- [Frontend README](./README.md) - Frontend documentation

---

**Dashboard Version**: 1.0.0  
**Last Updated**: January 23, 2026  
**Status**: Production Ready ✅
