"""OneBot WebSocket server."""

import logging
import asyncio
import json
from typing import Set
import websockets
from websockets.server import WebSocketServerProtocol
from universal_chat_bot.onebot.adapter import OneBotAdapter
from universal_chat_bot.onebot.models import OneBotRequest, OneBotEvent

logger = logging.getLogger(__name__)


class OneBotWebSocketServer:
    """WebSocket server for OneBot protocol."""

    def __init__(self, adapter: OneBotAdapter, host: str = "0.0.0.0", port: int = 6700):
        """
        Initialize the WebSocket server.

        Args:
            adapter: OneBot adapter instance
            host: Host to bind to
            port: Port to bind to
        """
        self.adapter = adapter
        self.host = host
        self.port = port
        self.clients: Set[WebSocketServerProtocol] = set()
        
        # Register self as event handler
        self.adapter.register_event_handler(self.broadcast_event)

    async def handler(self, websocket: WebSocketServerProtocol, path: str) -> None:
        """
        Handle WebSocket connection.

        Args:
            websocket: WebSocket connection
            path: Connection path
        """
        # Register client
        self.clients.add(websocket)
        logger.info(f"Client connected from {websocket.remote_address}")
        
        try:
            async for message in websocket:
                await self.handle_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Client disconnected from {websocket.remote_address}")
        finally:
            # Unregister client
            self.clients.discard(websocket)

    async def handle_message(self, websocket: WebSocketServerProtocol, message: str) -> None:
        """
        Handle incoming WebSocket message.

        Args:
            websocket: WebSocket connection
            message: Message string
        """
        try:
            # Parse message
            data = json.loads(message)
            
            # Create OneBot request
            request = OneBotRequest(
                action=data.get("action", ""),
                params=data.get("params", {}),
                echo=data.get("echo")
            )
            
            # Handle request
            response = self.adapter.handle_request(request)
            
            # Send response
            await websocket.send(json.dumps(response.dict(exclude_none=True)))
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON message: {message}")
            await websocket.send(json.dumps({
                "status": "failed",
                "retcode": 1400,
                "message": "Invalid JSON"
            }))
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await websocket.send(json.dumps({
                "status": "failed",
                "retcode": 1500,
                "message": str(e)
            }))

    def broadcast_event(self, event: OneBotEvent) -> None:
        """
        Broadcast an event to all connected clients.

        Args:
            event: Event to broadcast
        """
        if not self.clients:
            return
        
        # Convert event to JSON
        message = json.dumps(event.dict(exclude_none=True))
        
        # Broadcast to all clients
        disconnected_clients = set()
        for client in self.clients:
            try:
                asyncio.create_task(client.send(message))
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected_clients.add(client)
        
        # Remove disconnected clients
        self.clients -= disconnected_clients

    async def start(self) -> None:
        """Start the WebSocket server."""
        logger.info(f"Starting OneBot WebSocket server on {self.host}:{self.port}")
        async with websockets.serve(self.handler, self.host, self.port):
            await asyncio.Future()  # Run forever

    def run(self) -> None:
        """Run the WebSocket server (blocking)."""
        asyncio.run(self.start())
