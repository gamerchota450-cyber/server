
import asyncio
import websockets
from ws import websocket_handler
import os

async def main():
    """
    Main entry point for the IRONLINK WebSocket Server.
    """
    # For Railway, the port is set by the PORT environment variable.
    # Default to 8765 for local development.
    port = int(os.environ.get("PORT", 8765))
    host = "0.0.0.0"

    print("--- IRONLINK SERVER ---")
    print(f"Starting WebSocket server on {host}:{port}")

    async with websockets.serve(websocket_handler, host, port):
        print("Server is running. Waiting for connections...")
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer is shutting down.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

