# CM-Engine - Advanced Web Vulnerability Scanner

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

CM-Engine is an advanced web vulnerability scanner that focuses on niche detection capabilities often missed by commercial tools. Built with modern Python async architecture, it's designed for security researchers, bug bounty hunters, and penetration testers.

## 🎯 Features

- ✅ **Parameter Pollution Detection** - HTTP Parameter Pollution (HPP) across different server technologies
- ✅ **Cache Poisoning Tester** - Detect cacheable endpoints and test unkeyed inputs
- ✅ **Advanced SSRF Detection** - Cloud metadata enumeration, blind SSRF, protocol smuggling
- ✅ **JWT/API Vulnerability Scanner** - Algorithm confusion, weak secrets, header injection
- 🔄 **GraphQL Security Testing** - Introspection, IDOR automation, batch queries (coming soon)
- 🔄 **Business Logic Flaw Detection** - Race conditions, workflow bypasses (coming soon)
- 🔄 **Modern Framework Vulnerabilities** - Prototype pollution, SSTI, deserialization (coming soon)

## 🚀 Installation

### Quick Install (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/cm-engine
cd cm-engine

# Run the installation script
chmod +x install.sh
./install.sh

# Activate virtual environment
source venv/bin/activate

# Verify installation
python cm_engine.py --help
```

### Manual Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/cm-engine
cd cm-engine

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python cm_engine.py --help
```

### Docker Installation

```bash
# Build the image
docker build -t cm-engine .

# Run a scan
docker run cm-engine -u https://example.com

# With volume mounting for reports
docker run -v $(pwd)/reports:/app/reports cm-engine -u https://example.com -o json

# Using docker-compose (includes test environment)
docker-compose up -d
docker-compose exec cm-engine python cm_engine.py -u http://dvwa
```

### Requirements

See `requirements.txt` for full dependencies:
- aiohttp>=3.9.0
- PyYAML>=6.0.1
- colorama>=0.4.6
- cryptography>=41.0.7
- pyjwt>=2.8.0
- And more...

## 📖 Quick Start

### Basic Scan

```bash
# Scan a single target
python cm_engine.py -u https://target.com

# Scan with specific modules
python cm_engine.py -u https://target.com -m ssrf jwt

# JSON output
python cm_engine.py -u https://target.com -o json
```

### Advanced Usage

```bash
# With authentication
python cm_engine.py -u https://api.target.com --auth "Bearer eyJhbGc..."

# With basic auth
python cm_engine.py -u https://target.com --auth "username:password"

# Through proxy
python cm_engine.py -u https://target.com --proxy http://127.0.0.1:8080

# Rate limiting (5 req/sec)
python cm_engine.py -u https://target.com -r 5
```

## 🔍 Module Details

### 1. Parameter Pollution Detection

Detects HTTP Parameter Pollution vulnerabilities where duplicate parameters cause unexpected behavior.

**Detection Capabilities:**
- GET/POST parameter duplication
- Server-specific behavior (ASP.NET, PHP, J2EE)
- Nested structure pollution
- Header and cookie pollution

**Example:**
```bash
python cm_engine.py -u "https://target.com/api?user=admin" -m param_pollution
```

### 2. Cache Poisoning Tester

Identifies web cache poisoning vulnerabilities through unkeyed input testing.

**Detection Capabilities:**
- Cacheable endpoint identification
- Unkeyed header detection (X-Forwarded-Host, X-Original-URL, etc.)
- Cache control bypass testing
- Web cache deception attacks

**Example:**
```bash
python cm_engine.py -u https://target.com/static/page.html -m cache_poisoning
```

### 3. Advanced SSRF Detection

Goes beyond basic SSRF detection with modern techniques.

**Detection Capabilities:**
- Cloud metadata service enumeration (AWS, GCP, Azure)
- Blind SSRF via timing analysis
- DNS rebinding vulnerabilities
- Internal service fingerprinting
- Protocol smuggling (gopher, dict, file)

**Example:**
```bash
python cm_engine.py -u "https://target.com/api/fetch?url=http://example.com" -m ssrf
```

**Metadata Services Tested:**
- AWS: `http://169.254.169.254/latest/meta-data/`
- GCP: `http://metadata.google.internal/`
- Azure: `http://169.254.169.254/metadata/instance`

### 4. JWT/API Vulnerability Scanner

Comprehensive JWT security testing.

**Detection Capabilities:**
- Algorithm confusion (none, RS256/HS256)
- Weak secret brute forcing
- Header injection attacks
- API key exposure detection
- OAuth/OIDC misconfigurations

**Example:**
```bash
python cm_engine.py -u https://api.target.com/profile --auth "Bearer token" -m jwt
```

## 🏗️ Project Structure

```
cm-engine/
├── cm_engine.py          # Main scanner implementation
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── modules/             # Individual scanner modules (future)
│   ├── param_pollution.py
│   ├── cache_poisoning.py
│   ├── ssrf.py
│   └── jwt_scanner.py
├── plugins/             # Extensible plugins
├── config/              # Configuration files
│   └── signatures.yaml
├── tests/               # Unit tests
│   └── test_scanners.py
└── reports/             # Generated reports
```

## 🛡️ Security Considerations

**⚠️ IMPORTANT: Legal and Ethical Use Only**

CM-Engine is a powerful security testing tool. You must:

- ✅ Only test applications you own or have explicit written permission to test
- ✅ Respect rate limits and terms of service
- ✅ Use responsibly in bug bounty programs within their scope
- ❌ Never use against targets without authorization
- ❌ Do not use for malicious purposes

Unauthorized security testing may be illegal in your jurisdiction.

## 📊 Output Formats

### Text Output (Default)

```
============================================================
CM-ENGINE VULNERABILITY SCAN REPORT
============================================================

[CRITICAL] 1 issue(s)
------------------------------------------------------------

1. Server-Side Request Forgery (Cloud Metadata)
   Module: ssrf
   URL: https://target.com/api/fetch
   Evidence: Parameter 'url' allows cloud metadata access
   Remediation: Implement allowlist for external requests...
```

### JSON Output

```json
[
  {
    "module": "ssrf",
    "vulnerability": "Server-Side Request Forgery (Cloud Metadata)",
    "severity": "critical",
    "url": "https://target.com/api/fetch",
    "evidence": "Parameter 'url' allows cloud metadata access",
    "remediation": "Implement allowlist for external requests...",
    "timestamp": 1705843200.0
  }
]
```

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/

# Run with coverage
pytest --cov=cm_engine tests/
```

## 🔧 Configuration

Create a `config.yaml` file for custom settings:

```yaml
rate_limit: 10
timeout: 10
user_agent: "CM-Engine/1.0"

modules:
  ssrf:
    callback_domain: "your-callback-domain.com"
    metadata_timeout: 5
  
  jwt:
    common_secrets:
      - secret
      - password
      - admin
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-module`)
3. Commit your changes (`git commit -m 'Add amazing module'`)
4. Push to the branch (`git push origin feature/amazing-module`)
5. Open a Pull Request

## 🗺️ Roadmap

- [x] Core scanner engine with async requests
- [x] Parameter pollution detection
- [x] Cache poisoning tester
- [x] Advanced SSRF detection
- [x] JWT vulnerability scanner
- [ ] GraphQL introspection and IDOR automation
- [ ] Business logic flaw detection
- [ ] Prototype pollution scanner
- [ ] Template injection (SSTI) detection
- [ ] Deserialization attack detection
- [ ] WebSocket security testing
- [ ] Subdomain takeover automation
- [ ] HTML report generation with screenshots
- [ ] SQLite result storage
- [ ] Burp Suite plugin
- [ ] Docker container
- [ ] CI/CD pipeline

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Inspired by modern vulnerability research
- Built for the bug bounty and security research community
- Thanks to all contributors and testers

## 📞 Contact

- GitHub Issues: [Report bugs or request features](https://github.com/yourusername/cm-engine/issues)
- Twitter: [@yourhandle](https://twitter.com/yourhandle)

## ⚖️ Disclaimer

This tool is provided for educational and ethical testing purposes only. The authors are not responsible for any misuse or damage caused by this tool. Always ensure you have proper authorization before testing any systems.

---

**Built with ❤️ for the security community**