"""Tests for configuration utilities."""

import pytest
import tempfile
import os
from universal_chat_bot.utils import Config


def test_config_init():
    """Test Config initialization."""
    config = Config()
    assert config is not None
    assert config.config is not None


def test_config_get():
    """Test getting configuration values."""
    config = Config()
    
    # Test getting existing value
    bot_id = config.get("bot.id")
    assert bot_id is not None
    
    # Test getting non-existing value with default
    value = config.get("nonexistent.key", "default")
    assert value == "default"


def test_config_set():
    """Test setting configuration values."""
    config = Config()
    
    # Set a value
    config.set("test.key", "test_value")
    
    # Verify it was set
    assert config.get("test.key") == "test_value"


def test_config_save_and_load():
    """Test saving and loading configuration."""
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        temp_path = f.name
    
    try:
        # Create config and set value
        config1 = Config()
        config1.set("test.value", 123)
        
        # Save to file
        assert config1.save_to_file(temp_path)
        
        # Load from file
        config2 = Config(temp_path)
        assert config2.get("test.value") == 123
    finally:
        # Clean up
        if os.path.exists(temp_path):
            os.remove(temp_path)


def test_config_create_example():
    """Test creating example configuration."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        temp_path = f.name
    
    try:
        config = Config()
        assert config.create_example_config(temp_path)
        assert os.path.exists(temp_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
