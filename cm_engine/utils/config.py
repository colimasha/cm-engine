"""
Configuration management for CM-Engine
Handles tool paths, API keys, and settings
"""

import yaml
import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class ToolConfig:
    """Configuration for an external tool"""
    name: str
    enabled: bool = True
    path: Optional[str] = None
    timeout: int = 300
    extra_args: Dict[str, Any] = None

    def __post_init__(self):
        if self.extra_args is None:
            self.extra_args = {}


class Config:
    """Application configuration"""

    DEFAULT_CONFIG_PATHS = [
        Path.home() / ".cm-engine" / "config.yaml",
        Path.cwd() / "cm-engine.yaml",
        Path.cwd() / ".cm-engine.yaml",
    ]

    DEFAULT_CONFIG = {
        "tools": {
            "sherlock": {"enabled": True, "timeout": 300},
            "subfinder": {"enabled": True, "timeout": 120},
            "amass": {"enabled": False, "timeout": 600},
            "httpx": {"enabled": True, "timeout": 120},
            "dnsx": {"enabled": True, "timeout": 120},
            "ffuf": {"enabled": True, "timeout": 300},
            "jwt_tool": {"enabled": True, "timeout": 120},
            "nuclei": {"enabled": False, "timeout": 600},
        },
        "output": {
            "format": "json",
            "dir": "./reports",
            "verbose": False,
        },
        "api_keys": {},
    }

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = self._find_config(config_path)
        self.data = self._load_config()

    def _find_config(self, custom_path: Optional[Path]) -> Optional[Path]:
        """Find config file in standard locations"""
        if custom_path and custom_path.exists():
            return custom_path

        for path in self.DEFAULT_CONFIG_PATHS:
            if path.exists():
                logger.info(f"Using config file: {path}")
                return path

        logger.debug("No config file found, using defaults")
        return None

    def _load_config(self) -> Dict[str, Any]:
        """Load config from file or use defaults"""
        if not self.config_path:
            return self.DEFAULT_CONFIG.copy()

        try:
            with open(self.config_path, "r") as f:
                if self.config_path.suffix == ".yaml":
                    config = yaml.safe_load(f) or {}
                else:
                    config = json.load(f)

            # Merge with defaults
            merged = self.DEFAULT_CONFIG.copy()
            merged.update(config)
            return merged

        except Exception as e:
            logger.error(f"Error loading config: {e}, using defaults")
            return self.DEFAULT_CONFIG.copy()

    def get(self, key: str, default: Any = None) -> Any:
        """Get config value by dot notation (e.g., 'tools.sherlock.enabled')"""
        keys = key.split(".")
        value = self.data

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default

        return value if value is not None else default

    def get_tool_config(self, tool_name: str) -> ToolConfig:
        """Get configuration for a specific tool"""
        tool_data = self.get(f"tools.{tool_name}", {})
        return ToolConfig(
            name=tool_name,
            enabled=tool_data.get("enabled", True),
            path=tool_data.get("path"),
            timeout=tool_data.get("timeout", 300),
            extra_args=tool_data.get("extra_args", {}),
        )

    def save(self, path: Optional[Path] = None) -> None:
        """Save config to file"""
        target = path or self.config_path
        if not target:
            target = self.DEFAULT_CONFIG_PATHS[0]
            target.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(target, "w") as f:
                yaml.dump(self.data, f, default_flow_style=False)
            logger.info(f"Config saved to {target}")
        except Exception as e:
            logger.error(f"Error saving config: {e}")
