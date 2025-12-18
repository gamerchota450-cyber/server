
import json
import asyncio
from device_manager import register_device, unregister_device, get_device_by_websocket
from command_router import route_command

async def websocket_handler(websocket, path):
    """
    Handles incoming WebSocket connections and messages.
    """
    # The first message from a client should be a registration message.
    try:
        registration_message = await websocket.recv()
        data = json.loads(registration_message)
        
        # We differentiate between admin and agent based on the registration message
        client_type = data.get("type")
        
        if client_type == "agent":
            device_info = data.get("device_info")
            if not device_info or "device_id" not in device_info:
                await websocket.close(1008, "Invalid registration format.")
                return
            
            device_id = device_info["device_id"]
            register_device(device_id, websocket, device_info)
            print(f"Agent '{device_id}' connected.")
            
            try:
                # Keep the connection alive and listen for server-sent commands
                await listen_for_agent_commands(websocket)
            finally:
                unregister_device(device_id)
                print(f"Agent '{device_id}' disconnected.")

        elif client_type == "admin":
            # For simplicity, we can just label the admin connection
            # A real system might have admin accounts and sessions.
            print("Admin client connected.")
            try:
                # Listen for commands from the admin
                await listen_for_admin_commands(websocket)
            finally:
                print("Admin client disconnected.")
        
        else:
            print(f"Unknown client type '{client_type}' tried to connect.")
            await websocket.close(1008, "Unsupported client type.")

    except (json.JSONDecodeError, KeyError):
        print("Received invalid registration message.")
        await websocket.close(1008, "Invalid registration format.")
    except Exception as e:
        print(f"An error occurred in the main handler: {e}")
        # Ensure cleanup happens
        device = get_device_by_websocket(websocket)
        if device:
            unregister_device(device['device_id'])
        await websocket.close(1011, "An internal error occurred.")


async def listen_for_admin_commands(websocket):
    """
    Listens for messages from an admin client and routes them.
    """
    async for message in websocket:
        try:
            command_data = json.loads(message)
            # Route the command and get the response
            response = await route_command(command_data, admin_ws=websocket)
            # Send the response back to the admin
            await websocket.send(json.dumps(response))
        except json.JSONDecodeError:
            await websocket.send(json.dumps({"status": "error", "message": "Invalid JSON format."}))
        except Exception as e:
            print(f"Error processing admin command: {e}")
            await websocket.send(json.dumps({"status": "error", "message": f"Server error: {e}"}))


async def listen_for_agent_commands(websocket):
    """
    Waits for commands to be forwarded from the server to the agent.
    This function primarily keeps the connection alive. The actual command sending
    is handled by the command_router, which looks up the agent's websocket.
    """
    try:
        # This loop just waits. The agent's primary role is to respond.
        # It sends responses back through the same websocket after execution.
        while True:
            # We can implement a ping/pong here to keep the connection alive
            await asyncio.sleep(60) 
    except asyncio.CancelledError:
        # This is expected when the connection is closed.
        pass

