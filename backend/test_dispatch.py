import urllib.request
import json
import urllib.parse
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

status, vouchers = request("http://127.0.0.1:8000/vouchers/")
if status == 200 and vouchers:
    vid = vouchers[0]['id']
    params = urllib.parse.urlencode({
        "desp_mode": "Road",
        "veh_type": "Truck",
        "tot_no_of_veh": "1",
        "destination": "Central Depot",
        "driver_name": "John Doe",
        "escort_by": "Sgt. Smith"
    })
    url = f"http://127.0.0.1:8000/traffic/gate-pass/from-voucher/{vid}?{params}"
    print(f"URL: {url}")
    status, data = request(url, "POST")
    print(f"Dispatch: {status} -> {data}")
