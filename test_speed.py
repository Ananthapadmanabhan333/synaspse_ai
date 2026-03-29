import urllib.request, json, time

print("Firing orchestration cycle...")
start = time.time()
req = urllib.request.Request(
    "http://127.0.0.1:8000/api/orchestrate",
    method="POST", data=b"{}",
    headers={"Content-Type": "application/json"}
)
urllib.request.urlopen(req)
kick_time = time.time() - start
print(f"Kick-off latency: {kick_time:.3f}s")

# Poll until audit logs appear (background cycle done)
for i in range(30):
    time.sleep(0.5)
    r = urllib.request.urlopen("http://127.0.0.1:8000/api/data", timeout=5)
    data = json.loads(r.read())
    if len(data["audit_logs"]) > 0:
        total = time.time() - start
        print(f"\n✅ Cycle COMPLETE in {total:.2f}s")
        print(f"   Audit log entries : {len(data['audit_logs'])}")
        active = [v['name'] for v in data['vendors'] if v['is_active']]
        print(f"   Active vendor now : {active}")
        break
    print(f"  ...{(i+1)*0.5:.1f}s elapsed")
else:
    print("Cycle still running after 15s (background thread may need more time)")
