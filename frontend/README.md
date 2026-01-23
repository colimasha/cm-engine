# 🎨 CM-Engine Frontend

A comprehensive Streamlit dashboard for the CM-Engine security reconnaissance and vulnerability assessment framework.

## 🚀 Quick Start

### 1. Install Dependencies
```powershell
# Streamlit should already be installed from the main setup
pip install streamlit
```

### 2. Run the Dashboard
```powershell
# From the project root directory
streamlit run frontend/app.py
```

The dashboard will open in your browser at `http://localhost:8501`

### 3. Using the Dashboard

The dashboard has 4 main tabs:

#### 🔍 OSINT Recon
- **User Search**: Search for usernames across 300+ platforms
- **Domain Recon**: Discover subdomains and live hosts
- **Email Intelligence**: Check email presence across services
- **Email to Domain**: Find domain registrations from emails

#### 🔐 Vulnerability Scanning
- **JWT Analysis**: Analyze JWT tokens for vulnerabilities
- **API Scanning**: Scan API endpoints for common issues
- **API Endpoints**: Discover API endpoints via fuzzing
- **Business Logic**: Test for IDOR, price manipulation, workflow bypass

#### 🔗 Intelligence Correlation
- **Employee Profile**: Map employee info to infrastructure
- **Email Analysis**: Correlate email to attack surface
- **JWT Analysis**: Extract and correlate JWT data
- **Full Correlation**: Multi-source intelligence correlation
- **Attack Chains**: Generate attack chains from findings

#### 📊 Reports
- View all generated reports
- Export results to JSON
- Analytics dashboard

## 📋 Features

✅ **User-Friendly Interface**
- Intuitive tab-based navigation
- Real-time command execution
- JSON result display
- Error handling

✅ **Result Management**
- Automatic result export to JSON
- Results directory organization
- Timestamped filenames
- Report viewing

✅ **Configuration**
- Sidebar settings
- Verbose output option
- Export control
- Custom theme

## ⚙️ Configuration

Edit `.streamlit/config.toml` to customize:
- **Theme colors**: primaryColor, backgroundColor, etc.
- **Server settings**: Port, headless mode, auto-reload
- **Client settings**: Error details, layout

## 🐛 Troubleshooting

### "CM-Engine CLI not found"
Make sure:
1. `.venv` is properly configured
2. You've run `pip install -e .` from the project root
3. The venv is activated

### "Command timed out"
- Some reconnaissance can take time
- Increase timeout in `app.py` if needed
- Try searching with fewer targets

### Results not exporting
- Check that `results/` directory exists
- Ensure write permissions
- Try creating results folder manually: `mkdir results`

## 📦 Project Structure

```
frontend/
├── app.py                    # Main Streamlit dashboard
├── README.md                 # This file
├── .streamlit/
│   └── config.toml          # Streamlit configuration
└── requirements.txt         # Frontend dependencies (optional)
```

## 🔧 Advanced Usage

### Running on Custom Port
```powershell
streamlit run frontend/app.py --server.port 8080
```

### Running in Production Mode
```powershell
streamlit run frontend/app.py --logger.level=warning --server.headless=true
```

### Running with Custom Config
```powershell
streamlit run frontend/app.py --config.toml=/path/to/config.toml
```

## 📚 Documentation

- [Quick Reference](../QUICK_REFERENCE.md) - Command cheatsheet
- [Architecture](../ARCHITECTURE.md) - System design
- [API Reference](../API_REFERENCE.md) - Python API
- [Development](../DEVELOPMENT.md) - Extension guide

## 🎯 Next Steps

1. **Run the dashboard**: `streamlit run frontend/app.py`
2. **Install external tools**: See [INSTALLATION_COMPLETE.md](../INSTALLATION_COMPLETE.md)
3. **Try reconnaissance**: Use the OSINT Recon tab
4. **Run scans**: Use the Vulnerability Scanning tab
5. **Correlate findings**: Use the Intelligence Correlation tab
6. **View reports**: Check the Reports tab

## 💡 Tips

- **Longer commands**: Domain recon and full correlation take longer - be patient!
- **Empty results**: Missing tools will show errors. Install them from [INSTALLATION_COMPLETE.md](../INSTALLATION_COMPLETE.md)
- **JSON export**: Enable "Export Results" in the sidebar to save all results
- **Verbose mode**: Enable "Verbose Output" in the sidebar for detailed logging

## 🚀 Performance

- Initial load: ~2-3 seconds
- Recon commands: 10-60 seconds (depending on target)
- Scan commands: 20-120 seconds (depending on scope)
- Results display: <1 second

## 📞 Support

For issues or questions:
1. Check [INSTALLATION_COMPLETE.md](../INSTALLATION_COMPLETE.md) troubleshooting
2. Review command documentation in [API_REFERENCE.md](../API_REFERENCE.md)
3. See code examples in [QUICKSTART.md](../QUICKSTART.md)

---

**Version**: 1.0.0  
**Built With**: Streamlit, Python 3.14+  
**License**: MIT
