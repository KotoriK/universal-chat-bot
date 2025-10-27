"""Main bot class that orchestrates all components."""

import logging
import time
from typing import Optional
from universal_chat_bot.core import WindowManager, ImageRecognizer, InputSimulator
from universal_chat_bot.models import ChatWindowModel, MessageListModel, UserProfileModel
from universal_chat_bot.onebot import OneBotAdapter, OneBotHTTPServer, OneBotWebSocketServer
from universal_chat_bot.utils import Config

logger = logging.getLogger(__name__)


class UniversalChatBot:
    """Main bot class that integrates all components."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the Universal Chat Bot.

        Args:
            config: Configuration object (creates default if None)
        """
        self.config = config or Config()
        self._setup_logging()
        
        # Initialize core components
        self.window_manager = WindowManager()
        self.recognizer = ImageRecognizer()
        self.simulator = InputSimulator(pause=self.config.get("input.pause", 0.1))
        
        # Initialize UI models
        self.chat_window = ChatWindowModel(
            self.window_manager,
            self.recognizer,
            self.simulator
        )
        self.message_list = MessageListModel(
            self.window_manager,
            self.recognizer,
            self.simulator
        )
        self.user_profile = UserProfileModel(
            self.window_manager,
            self.recognizer,
            self.simulator
        )
        
        # Initialize OneBot adapter
        bot_id = self.config.get("bot.id", "universal_bot")
        self.onebot_adapter = OneBotAdapter(
            self.chat_window,
            self.message_list,
            bot_id=bot_id
        )
        
        # Initialize servers (but don't start yet)
        self.http_server: Optional[OneBotHTTPServer] = None
        self.ws_server: Optional[OneBotWebSocketServer] = None
        
        logger.info("Universal Chat Bot initialized")

    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        log_level = self.config.get("logging.level", "INFO")
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    def setup(self) -> bool:
        """
        Setup the bot by configuring all components.

        Returns:
            True if setup successful, False otherwise
        """
        try:
            # Find and activate chat window
            window_title = self.config.get("window.title")
            if window_title:
                exact_match = self.config.get("window.exact_match", False)
                window = self.window_manager.find_window_by_title(window_title, exact=exact_match)
                if window:
                    self.window_manager.activate_window(window)
                    logger.info(f"Found and activated window: {window_title}")
                else:
                    logger.warning(f"Window not found: {window_title}")
            
            # Configure chat window regions
            message_region = self.config.get("regions.chat_window.message")
            input_region = self.config.get("regions.chat_window.input")
            send_button = self.config.get("regions.chat_window.send_button")
            
            if message_region and input_region and send_button:
                self.chat_window.set_regions(
                    tuple(message_region),
                    tuple(input_region),
                    tuple(send_button)
                )
                logger.info("Chat window regions configured")
            
            # Configure message list region
            list_region = self.config.get("regions.message_list.list")
            if list_region:
                self.message_list.set_list_region(*list_region)
                logger.info("Message list region configured")
            
            # Configure user profile region
            profile_region = self.config.get("regions.user_profile.profile")
            if profile_region:
                self.user_profile.set_profile_region(*profile_region)
                logger.info("User profile region configured")
            
            # Load templates
            templates = self.config.get("templates", {})
            for name, path in templates.items():
                self.recognizer.load_template(name, path)
            
            logger.info("Bot setup complete")
            return True
        except Exception as e:
            logger.error(f"Error during setup: {e}")
            return False

    def start_onebot_servers(self) -> None:
        """Start OneBot HTTP and WebSocket servers based on configuration."""
        # Start HTTP server if enabled
        if self.config.get("onebot.http.enabled", True):
            host = self.config.get("onebot.http.host", "0.0.0.0")
            port = self.config.get("onebot.http.port", 5700)
            self.http_server = OneBotHTTPServer(self.onebot_adapter, host, port)
            logger.info(f"OneBot HTTP server will start on {host}:{port}")
        
        # Start WebSocket server if enabled
        if self.config.get("onebot.websocket.enabled", True):
            host = self.config.get("onebot.websocket.host", "0.0.0.0")
            port = self.config.get("onebot.websocket.port", 6700)
            self.ws_server = OneBotWebSocketServer(self.onebot_adapter, host, port)
            logger.info(f"OneBot WebSocket server will start on {host}:{port}")

    def run_http_server(self) -> None:
        """Run the HTTP server (blocking)."""
        if self.http_server:
            self.http_server.run()
        else:
            logger.error("HTTP server not initialized")

    def run_ws_server(self) -> None:
        """Run the WebSocket server (blocking)."""
        if self.ws_server:
            self.ws_server.run()
        else:
            logger.error("WebSocket server not initialized")

    def capture_screenshot(self) -> Optional[object]:
        """
        Capture a screenshot of the current window.

        Returns:
            Screenshot as numpy array or None if failed
        """
        return self.window_manager.capture_window()

    def list_windows(self):
        """
        List all available windows.

        Returns:
            List of window titles
        """
        return self.window_manager.list_windows()


def main():
    """Main entry point for the bot."""
    import sys
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Parse command line arguments
    config_path = None
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
    
    # Create bot instance
    if config_path:
        config = Config(config_path)
        bot = UniversalChatBot(config)
    else:
        logger.warning("No configuration file specified, using defaults")
        logger.info("To create an example config: python -m universal_chat_bot.bot --create-config config.yaml")
        
        if len(sys.argv) > 1 and sys.argv[1] == "--create-config":
            if len(sys.argv) > 2:
                config = Config()
                config.create_example_config(sys.argv[2])
                return
            else:
                logger.error("Please specify config file path")
                return
        
        bot = UniversalChatBot()
    
    # Setup bot
    if not bot.setup():
        logger.error("Bot setup failed")
        return
    
    # Start OneBot servers
    bot.start_onebot_servers()
    
    # Run HTTP server (blocking)
    logger.info("Starting Universal Chat Bot...")
    bot.run_http_server()


if __name__ == "__main__":
    main()
