"""Tests for core modules."""

import pytest
from universal_chat_bot.core import WindowManager, ImageRecognizer, InputSimulator


def test_window_manager_init():
    """Test WindowManager initialization."""
    wm = WindowManager()
    assert wm is not None
    assert wm.current_window is None


def test_window_manager_list_windows():
    """Test listing windows."""
    wm = WindowManager()
    windows = wm.list_windows()
    assert isinstance(windows, list)


def test_image_recognizer_init():
    """Test ImageRecognizer initialization."""
    ir = ImageRecognizer()
    assert ir is not None
    assert len(ir.templates) == 0


def test_input_simulator_init():
    """Test InputSimulator initialization."""
    sim = InputSimulator(pause=0.1)
    assert sim is not None
    assert sim.pause == 0.1


def test_input_simulator_get_mouse_position():
    """Test getting mouse position."""
    sim = InputSimulator()
    pos = sim.get_mouse_position()
    assert isinstance(pos, tuple)
    assert len(pos) == 2
    assert isinstance(pos[0], int)
    assert isinstance(pos[1], int)
