# Project Migration Notice

## Architecture Change

The project has been **restructured from a monolithic script to a modular package**.

### Old Structure
```
cm_engine.py (single 500+ line file)
```

### New Structure
```
cm_engine/                    # Package
├── __init__.py
├── osint/                    # OSINT modules
├── scanning/                 # Scanning modules
├── correlation/              # Correlation engine
├── utils/                    # Shared utilities
└── cli/                      # CLI framework
```

## Benefits

✅ **Modular** - Each tool has its own wrapper  
✅ **Scalable** - Easy to add new tools/features  
✅ **Testable** - Each module can be tested independently  
✅ **Maintainable** - Clear separation of concerns  
✅ **Extensible** - Easy to customize/fork  

## What Changed

### Before
```python
# Single file with everything
from cm_engine import find_vulnerabilities, scan_api, etc.
```

### Now
```python
# Modular imports
from cm_engine.osint import UsernameRecon, DomainRecon
from cm_engine.scanning import JWTScanner, APIScanner
from cm_engine.correlation import Correlator
```

## Migration Notes

- The old `cm_engine.py` is still present for reference
- All CLI entry points work through the new `cm_engine.cli` package
- Configuration moved to YAML format
- Tool outputs standardized to JSON

## Getting Started

See [QUICKSTART.md](QUICKSTART.md) for setup instructions.
See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed documentation.

## Future Work

The modular structure enables:
- [ ] Web UI for result visualization
- [ ] Database persistence for findings
- [ ] Plugin system for custom tools
- [ ] REST API for integration
- [ ] Collaborative workspaces
