# Development Guide

This guide is for developers who want to contribute to or extend Universal Chat Bot.

## Development Setup

### Prerequisites

- Python 3.8+
- Git
- Virtual environment tool (venv or virtualenv)

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/KotoriK/universal-chat-bot.git
cd universal-chat-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"
# Or alternatively:
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## Project Structure

```
universal-chat-bot/
├── src/universal_chat_bot/    # Main package
│   ├── core/                   # Core automation modules
│   ├── models/                 # UI model abstractions
│   ├── onebot/                 # OneBot protocol implementation
│   ├── utils/                  # Utilities (config, etc.)
│   └── bot.py                  # Main bot orchestration
├── tests/                      # Test files
├── docs/                       # Documentation
├── pyproject.toml             # Project metadata and dependencies
├── setup.py                   # Setup script
├── requirements.txt           # Runtime dependencies
├── requirements-dev.txt       # Development dependencies
└── config.example.yaml        # Example configuration
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=universal_chat_bot --cov-report=html

# Run specific test file
pytest tests/test_core.py

# Run with verbose output
pytest -v
```

## Code Style

### Formatting

We use `black` for code formatting:

```bash
# Format all code
black src/ tests/

# Check formatting without modifying
black --check src/ tests/
```

### Linting

We use `flake8` for linting:

```bash
# Lint all code
flake8 src/ tests/

# Lint with specific config
flake8 --max-line-length=100 src/
```

### Type Checking

We use `mypy` for type checking:

```bash
# Type check
mypy src/
```

## Adding New Features

### Adding a New UI Model

1. Create a new file in `src/universal_chat_bot/models/`
2. Inherit from `UIModel` base class:

```python
from universal_chat_bot.models.base import UIModel
import numpy as np

class MyNewModel(UIModel):
    def detect(self, screenshot: np.ndarray) -> bool:
        # Implement detection logic
        pass
    
    def get_state(self, screenshot: np.ndarray) -> dict:
        # Implement state extraction
        pass
```

3. Add model-specific methods
4. Export in `models/__init__.py`
5. Add tests in `tests/test_models.py`
6. Update documentation

### Adding a New OneBot Action

1. Add handler method in `OneBotAdapter`:

```python
def _handle_my_action(self, params: Dict[str, Any]) -> OneBotResponse:
    try:
        # Implement action logic
        result = self.chat_window.do_something(params)
        return OneBotResponse(
            status="ok",
            retcode=0,
            data=result
        )
    except Exception as e:
        return OneBotResponse(
            status="failed",
            retcode=1500,
            message=str(e)
        )
```

2. Register handler in `handle_request()` method
3. Add tests for the new action
4. Document the action

### Adding a New Recognition Method

1. Add method to `ImageRecognizer`:

```python
def my_recognition_method(
    self,
    screenshot: np.ndarray,
    **kwargs
) -> Optional[Tuple[int, int, int, int]]:
    # Implement recognition algorithm
    pass
```

2. Add configuration options if needed
3. Write unit tests
4. Document usage

## Testing Guidelines

### Unit Tests

- Test individual components in isolation
- Mock external dependencies
- Aim for >80% code coverage

### Integration Tests

- Test component interactions
- Use real but simple test cases
- Mock OS-level operations when necessary

### Example Test

```python
def test_window_manager_find_window():
    wm = WindowManager()
    # Mock or use test window
    window = wm.find_window_by_title("Test Window")
    assert window is not None or window is None  # Both valid
```

## Documentation

### Docstrings

Follow Google-style docstrings:

```python
def my_function(param1: str, param2: int) -> bool:
    """
    Brief description of function.

    Longer description if needed.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When invalid input provided
    """
    pass
```

### Documentation Files

- Update README.md for user-facing changes
- Update ARCHITECTURE.md for design changes
- Add examples to docs/ for new features

## Debugging

### Logging

Use Python's logging module:

```python
import logging
logger = logging.getLogger(__name__)

logger.debug("Detailed information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
```

### Interactive Debugging

```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use built-in breakpoint() in Python 3.7+
breakpoint()
```

### Testing Recognition

```python
# Test image recognition interactively
from universal_chat_bot.core import WindowManager, ImageRecognizer

wm = WindowManager()
ir = ImageRecognizer()

screenshot = wm.capture_window()
# Display screenshot
import cv2
cv2.imshow("Screenshot", screenshot)
cv2.waitKey(0)

# Test OCR
text = ir.ocr_region(screenshot, 100, 100, 200, 50)
print(f"Extracted text: {text}")
```

## Performance Profiling

### Using cProfile

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Your code here

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)  # Top 20 functions
```

### Using line_profiler

```bash
# Install
pip install line_profiler

# Add @profile decorator to functions
# Run with:
kernprof -l -v script.py
```

## Contributing

### Workflow

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes and commit: `git commit -am 'Add my feature'`
4. Run tests: `pytest`
5. Format code: `black src/ tests/`
6. Push to branch: `git push origin feature/my-feature`
7. Create a Pull Request

### Commit Messages

Follow conventional commits:

```
feat: Add new feature
fix: Fix bug
docs: Update documentation
test: Add tests
refactor: Refactor code
style: Format code
chore: Update dependencies
```

### Pull Request Guidelines

- Describe what your PR does
- Reference related issues
- Include tests for new features
- Update documentation
- Ensure CI passes

## Common Development Tasks

### Running the Bot in Development

```bash
# With development config
python -m universal_chat_bot.bot config.dev.yaml

# With debug logging
LOG_LEVEL=DEBUG python -m universal_chat_bot.bot config.yaml
```

### Generating Documentation

```bash
# Using sphinx (if configured)
cd docs
make html

# View documentation
open _build/html/index.html
```

### Building Distribution

```bash
# Build wheel and source distribution
python -m build

# Install from wheel
pip install dist/universal_chat_bot-0.1.0-py3-none-any.whl
```

## Troubleshooting Development Issues

### Import Errors

- Ensure package is installed in editable mode: `pip install -e .`
- Check PYTHONPATH includes src directory

### Test Failures

- Check test dependencies are installed
- Run tests with `-v` for verbose output
- Check for platform-specific issues

### IDE Setup

#### VSCode

Create `.vscode/settings.json`:

```json
{
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "python.testing.pytestEnabled": true
}
```

#### PyCharm

- Mark `src` as sources root
- Enable pytest as test runner
- Configure black as formatter

## Resources

- [MaaFramework Documentation](https://github.com/MaaXYZ/MaaFramework)
- [OneBot Protocol Specification](https://onebot.dev/)
- [OpenCV Python Tutorials](https://docs.opencv.org/master/d6/d00/tutorial_py_root.html)
- [PyAutoGUI Documentation](https://pyautogui.readthedocs.io/)

## Getting Help

- Open an issue on GitHub
- Check existing issues and PRs
- Read the documentation
- Review reference implementations
