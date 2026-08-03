import urllib.request
import json
import urllib.error

def request(url, method="GET", payload=None):
    req = urllib.request.Request(url, method=method)
    if payload:
        req.data = json.dumps(payload).encode('utf-8')
        req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req) as response:
            return response.status, json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8')
    except Exception as e:
        return 0, str(e)

# Create draft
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
            "part_no": "TEST-123"
        }
    ]
}

status, data = request("http://127.0.0.1:8000/demands/", "POST", payload)
print(f"Create: {status} -> {data}")

if status == 200:
    demand_id = data.get("id")
    # Submit draft
    status, data = request(f"http://127.0.0.1:8000/demands/{demand_id}/submit", "POST")
    print(f"Submit: {status} -> {data}")
