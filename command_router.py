
import json
import asyncio
from device_manager import get_all_devices, get_device_details, get_device_websocket

async def route_command(command_data, admin_ws):
    """
    Routes a command from an admin to the appropriate device or handles it directly.
    """
    command = command_data.get("command")
    device_id = command_data.get("device_id")

    # Global commands that don't need a specific device
    if command == "list_devices":
        devices = get_all_devices()
        return {"status": "success", "command": command, "devices": devices}

    # Commands that require a device_id
    if not device_id:
        return {"status": "error", "message": "No device_id specified for command."}

    if command == "get_details":
        details = get_device_details(device_id)
        if details:
            return {"status": "success", "command": command, "details": details}
        else:
            return {"status": "error", "message": "Device not found."}

    # All other commands need to be forwarded to an agent
    agent_ws = get_device_websocket(device_id)
    if not agent_ws:
        return {"status": "error", "message": f"Device '{device_id}' is not online."}

    try:
        # Forward the command to the agent
        await agent_ws.send(json.dumps(command_data))
        
        # Wait for the agent's response
        # Set a timeout to avoid waiting forever if the agent doesn't respond
        response_from_agent = await asyncio.wait_for(agent_ws.recv(), timeout=20.0)
        
        # The agent's response is a JSON string, which we parse and forward back to the admin
        return json.loads(response_from_agent)

    except asyncio.TimeoutError:
        return {"status": "error", "message": f"No response from agent '{device_id}'."}
    except Exception as e:
        return {"status": "error", "message": f"An error occurred while communicating with the agent: {e}"}

