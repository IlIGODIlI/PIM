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

# Get vouchers
status, vouchers = request("http://127.0.0.1:8000/vouchers/")
print(f"Vouchers: {status} -> {vouchers}")

if status == 200 and vouchers:
    vid = vouchers[0]['id']
    print(f"Testing with Voucher {vid}")
    
    # Test Packing
    status, data = request(f"http://127.0.0.1:8000/packing/from-voucher/{vid}?weight_kgs=10&volume_mtr=2", "POST")
    print(f"Packing: {status} -> {data}")
    
    # Test Dispatch
    status, data = request(f"http://127.0.0.1:8000/traffic/gate-pass/from-voucher/{vid}?vehicle_details=Truck&escort_details=John", "POST")
    print(f"Dispatch: {status} -> {data}")
    
    # Test Receipt
    status, data = request(f"http://127.0.0.1:8000/receipts/from-voucher/{vid}", "POST")
    print(f"Receipt: {status} -> {data}")
