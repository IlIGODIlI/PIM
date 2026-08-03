import urllib.request
import json

url = "http://127.0.0.1:8000/demands/"
payload = {
    "requesting_unit_id": "11111111-1111-1111-1111-11111111111a",
    "issuing_depot_id": "22222222-2222-2222-2222-22222222222a",
    "precedence": "Routine",
    "type_of_issue": "LP ESG",
    "authority": "Initial Scaling",
    "items": [
        {
            "material_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
            "quantity_demanded": 1,
            "part_no": ""
        }
    ]
}

req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req) as response:
        print(f"Status Code: {response.status}")
        print(f"Response: {response.read().decode('utf-8')}")
except Exception as e:
    print(f"Error: {e}")
    if hasattr(e, 'read'):
        print(e.read().decode('utf-8'))
