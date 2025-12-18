
# This dictionary will store the state of all connected devices.
# Key: device_id
# Value: a dictionary with 'websocket' object and 'device_info'
_connected_devices = {}

def register_device(device_id, websocket, device_info):
    """
    Adds a new device to the registry.
    """
    _connected_devices[device_id] = {
        "websocket": websocket,
        "device_info": device_info
    }

def unregister_device(device_id):
    """
    Removes a device from the registry.
    """
    if device_id in _connected_devices:
        del _connected_devices[device_id]

def get_device_websocket(device_id):
    """
    Returns the websocket object for a given device_id.
    """
    device = _connected_devices.get(device_id)
    if device:
        return device["websocket"]
    return None

def get_all_devices():
    """
    Returns a list of device info for all connected devices.
    """
    return [_connected_devices[dev_id]["device_info"] for dev_id in _connected_devices]

def get_device_details(device_id):
    """
    Returns the full device info dictionary for a specific device.
    """
    device = _connected_devices.get(device_id)
    if device:
        return device["device_info"]
    return None

def get_device_by_websocket(websocket):
    """
    Finds a device by its websocket object. Used for cleanup.
    """
    for device_id, data in _connected_devices.items():
        if data["websocket"] == websocket:
            return {"device_id": device_id, **data["device_info"]}
    return None

