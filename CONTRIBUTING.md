# Contributing to CM-Engine

Thank you for your interest in contributing to CM-Engine! This document provides guidelines and instructions for contributing.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Python version, etc.)
- Relevant logs or error messages

### Suggesting Enhancements

We welcome feature suggestions! Please create an issue with:
- Clear description of the feature
- Use cases and benefits
- Example usage if applicable
- Any relevant examples from other tools

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/cm-engine
   cd cm-engine
   git remote add upstream https://github.com/original/cm-engine
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write clear, documented code
   - Follow the existing code style
   - Add tests for new functionality
   - Update documentation as needed

4. **Test your changes**
   ```bash
   # Run the test suite
   pytest tests/ -v
   
   # Check code style
   black .
   flake8 .
   
   # Test manually
   python cm_engine.py -u https://example.com
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add new vulnerability scanner for XYZ"
   ```

6. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```
   Then create a Pull Request on GitHub

## 📝 Code Style Guidelines

### Python Style

We follow PEP 8 with some modifications:
- Maximum line length: 100 characters
- Use type hints where appropriate
- Use async/await for I/O operations
- Docstrings for all public functions and classes

Example:
```python
async def scan(self, url: str) -> List[Finding]:
    """
    Scan target URL for vulnerabilities.
    
    Args:
        url: Target URL to scan
        
    Returns:
        List of Finding objects
        
    Raises:
        ValueError: If URL is invalid
    """
    # Implementation
```

### Commit Messages

Follow conventional commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Adding or updating tests
- `refactor:` Code refactoring
- `perf:` Performance improvements
- `chore:` Maintenance tasks

Examples:
```
feat: add GraphQL introspection scanner
fix: handle timeout errors in SSRF module
docs: update installation instructions
test: add tests for JWT scanner
```

## 🧩 Adding New Vulnerability Modules

To add a new scanner module:

1. **Create the scanner class** in `cm_engine.py` or `modules/your_module.py`:

```python
class YourScanner:
    def __init__(self, requester: Requester):
        self.requester = requester
    
    async def scan(self, url: str) -> List[Finding]:
        """Scan for your vulnerability type"""
        findings = []
        
        # Your detection logic here
        
        return findings
```

2. **Register in CMEngine**:

```python
scanners = {
    "your_scanner": YourScanner(requester),
    # ... other scanners
}
```

3. **Add tests** in `tests/test_scanners.py`:

```python
@pytest.mark.asyncio
async def test_your_scanner(mock_requester):
    """Test your scanner"""
    scanner = YourScanner(mock_requester)
    findings = await scanner.scan("https://example.com")
    assert isinstance(findings, list)
```

4. **Update documentation**:
   - Add module description to README.md
   - Add usage examples
   - Document detection capabilities

## 🧪 Testing Guidelines

### Writing Tests

- Use pytest and pytest-asyncio
- Mock external HTTP requests
- Test both success and failure cases
- Aim for >80% code coverage

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_scanners.py::test_ssrf_detection -v

# With coverage
pytest --cov=. --cov-report=html

# Run integration tests
pytest -m integration
```

## 📚 Documentation

### Code Documentation

- Use docstrings for all public APIs
- Include type hints
- Add inline comments for complex logic
- Update README.md for user-facing changes

### README Updates

When adding features, update:
- Features list
- Usage examples
- Module details section
- Configuration options

## 🔒 Security Guidelines

### Responsible Disclosure

If you find a security vulnerability in CM-Engine itself:
1. **DO NOT** create a public issue
2. Email security@yourcompany.com
3. Provide details and reproduction steps
4. Allow time for us to address it

### Adding Security Checks

When adding vulnerability detection:
- Minimize false positives
- Use multiple verification steps
- Avoid destructive tests
- Respect rate limits
- Handle authentication properly

### Ethical Use

Remember that CM-Engine is a security tool:
- Only add detection for legitimate vulnerabilities
- Include remediation advice
- Do not add exploitation capabilities
- Consider the impact of your changes

## 🏗️ Project Structure

```
cm-engine/
├── cm_engine.py          # Main scanner implementation
├── requirements.txt      # Python dependencies
├── setup.py             # Package setup
├── install.sh           # Installation script
├── Dockerfile           # Docker container
├── docker-compose.yml   # Docker compose config
├── .github/
│   └── workflows/
│       └── ci.yml       # GitHub Actions CI/CD
├── modules/             # Individual scanner modules
├── config/              # Configuration files
├── tests/               # Test suite
│   └── test_scanners.py
├── reports/             # Generated reports
└── docs/                # Additional documentation
```

## 🚦 Review Process

Pull requests will be reviewed for:
1. **Functionality** - Does it work as intended?
2. **Code Quality** - Is it clean, readable, maintainable?
3. **Tests** - Are there adequate tests?
4. **Documentation** - Is it properly documented?
5. **Security** - Are there any security concerns?

## 💬 Getting Help

- **Questions**: Open a discussion on GitHub
- **Bugs**: Create an issue with bug template
- **Chat**: Join our Discord/Slack (if available)
- **Email**: contact@yourcompany.com

## 📜 Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the community
- Show empathy towards others

### Unacceptable Behavior

- Harassment or discrimination
- Trolling or insulting comments
- Personal or political attacks
- Publishing private information
- Unethical use of the tool

## 🎯 Priority Areas

We're especially interested in contributions for:
- [ ] New vulnerability scanners
- [ ] GraphQL security testing
- [ ] Business logic flaw detection
- [ ] Improved false positive reduction
- [ ] Performance optimizations
- [ ] HTML report generation
- [ ] Integration with other tools
- [ ] Documentation improvements

## 📋 Checklist

Before submitting a PR, ensure:
- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] Commit messages follow conventions
- [ ] No merge conflicts
- [ ] Branch is up to date with main

## 🙏 Recognition

Contributors will be:
- Listed in README.md
- Mentioned in release notes
- Given credit in commit history

Thank you for contributing to CM-Engine! 🚀