"""OneBot HTTP API server."""

import logging
from typing import Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import uvicorn
from universal_chat_bot.onebot.adapter import OneBotAdapter
from universal_chat_bot.onebot.models import OneBotRequest, OneBotResponse

logger = logging.getLogger(__name__)


class OneBotHTTPServer:
    """HTTP server for OneBot protocol."""

    def __init__(self, adapter: OneBotAdapter, host: str = "0.0.0.0", port: int = 5700):
        """
        Initialize the HTTP server.

        Args:
            adapter: OneBot adapter instance
            host: Host to bind to
            port: Port to bind to
        """
        self.adapter = adapter
        self.host = host
        self.port = port
        self.app = FastAPI(title="Universal Chat Bot - OneBot API")
        self._setup_routes()

    def _setup_routes(self) -> None:
        """Setup API routes."""

        @self.app.get("/")
        async def root():
            """Root endpoint."""
            return {
                "name": "Universal Chat Bot",
                "protocol": "OneBot v11",
                "version": "0.1.0"
            }

        @self.app.post("/{action}")
        async def handle_action(action: str, request: Request):
            """
            Handle OneBot API action.

            Args:
                action: Action name
                request: FastAPI request object

            Returns:
                OneBot response
            """
            try:
                # Parse request body
                body = await request.json()
                
                # Create OneBot request
                onebot_request = OneBotRequest(
                    action=action,
                    params=body.get("params", body),  # Support both formats
                    echo=body.get("echo")
                )
                
                # Handle request
                response = self.adapter.handle_request(onebot_request)
                
                # Return response
                return JSONResponse(
                    status_code=200,
                    content=response.dict(exclude_none=True)
                )
            except Exception as e:
                logger.error(f"Error handling action {action}: {e}")
                return JSONResponse(
                    status_code=500,
                    content={
                        "status": "failed",
                        "retcode": 1500,
                        "message": str(e)
                    }
                )

        @self.app.get("/get_login_info")
        async def get_login_info():
            """Get bot login info."""
            onebot_request = OneBotRequest(action="get_login_info")
            response = self.adapter.handle_request(onebot_request)
            return response.dict(exclude_none=True)

    def run(self, **kwargs) -> None:
        """
        Run the HTTP server.

        Args:
            **kwargs: Additional arguments for uvicorn.run
        """
        logger.info(f"Starting OneBot HTTP server on {self.host}:{self.port}")
        uvicorn.run(
            self.app,
            host=self.host,
            port=self.port,
            **kwargs
        )

    async def start(self) -> None:
        """Start the server asynchronously."""
        config = uvicorn.Config(
            self.app,
            host=self.host,
            port=self.port,
            log_level="info"
        )
        server = uvicorn.Server(config)
        await server.serve()
