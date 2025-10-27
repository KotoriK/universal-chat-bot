"""Configuration management utilities."""

import logging
import yaml
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class Config:
    """Configuration manager for the bot."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the configuration manager.

        Args:
            config_path: Path to configuration file (YAML)
        """
        self.config_path = config_path
        self.config: Dict[str, Any] = self._load_default_config()
        
        if config_path:
            self.load_from_file(config_path)

    def _load_default_config(self) -> Dict[str, Any]:
        """
        Load default configuration.

        Returns:
            Default configuration dictionary
        """
        return {
            "bot": {
                "id": "universal_bot",
                "name": "Universal Chat Bot",
            },
            "window": {
                "title": "",  # Window title to search for
                "exact_match": False,
            },
            "regions": {
                "chat_window": {
                    "message": None,  # [x, y, width, height]
                    "input": None,  # [x, y, width, height]
                    "send_button": None,  # [x, y]
                },
                "message_list": {
                    "list": None,  # [x, y, width, height]
                },
                "user_profile": {
                    "profile": None,  # [x, y, width, height]
                },
            },
            "templates": {
                # Template name: path to template image
            },
            "onebot": {
                "http": {
                    "enabled": True,
                    "host": "0.0.0.0",
                    "port": 5700,
                },
                "websocket": {
                    "enabled": True,
                    "host": "0.0.0.0",
                    "port": 6700,
                },
            },
            "recognition": {
                "ocr_lang": "eng+chi_sim",
                "template_threshold": 0.8,
            },
            "input": {
                "pause": 0.1,  # Pause between actions (seconds)
            },
            "logging": {
                "level": "INFO",
            },
        }

    def load_from_file(self, config_path: str) -> bool:
        """
        Load configuration from a YAML file.

        Args:
            config_path: Path to configuration file

        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                file_config = yaml.safe_load(f)
            
            # Merge with default config
            self._merge_config(self.config, file_config)
            logger.info(f"Loaded configuration from {config_path}")
            return True
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {config_path}")
            return False
        except yaml.YAMLError as e:
            logger.error(f"Error parsing configuration file: {e}")
            return False
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            return False

    def _merge_config(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """
        Recursively merge override config into base config.

        Args:
            base: Base configuration dictionary
            override: Override configuration dictionary
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value by key path.

        Args:
            key: Configuration key (dot-separated path, e.g., "onebot.http.port")
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value

    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value by key path.

        Args:
            key: Configuration key (dot-separated path)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config or not isinstance(config[k], dict):
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value

    def save_to_file(self, config_path: Optional[str] = None) -> bool:
        """
        Save configuration to a YAML file.

        Args:
            config_path: Path to save to (uses loaded path if None)

        Returns:
            True if saved successfully, False otherwise
        """
        path = config_path or self.config_path
        if not path:
            logger.error("No configuration path specified")
            return False

        try:
            with open(path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
            logger.info(f"Saved configuration to {path}")
            return True
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            return False

    def create_example_config(self, path: str) -> bool:
        """
        Create an example configuration file.

        Args:
            path: Path to create example config

        Returns:
            True if created successfully, False otherwise
        """
        try:
            example_config = self._load_default_config()
            # Add some example values
            example_config["window"]["title"] = "WeChat"
            example_config["regions"]["chat_window"]["message"] = [100, 100, 500, 400]
            example_config["regions"]["chat_window"]["input"] = [100, 520, 500, 80]
            example_config["regions"]["chat_window"]["send_button"] = [620, 540]
            
            with open(path, 'w', encoding='utf-8') as f:
                yaml.dump(example_config, f, default_flow_style=False, allow_unicode=True)
            
            logger.info(f"Created example configuration at {path}")
            return True
        except Exception as e:
            logger.error(f"Error creating example config: {e}")
            return False
