import requests
import time
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

SCW_SECRET_KEY = "5bb07f59-bc51-4dbe-95c5-1357e668a2e6"
ZONE = "fr-par-1"
HEADERS = {"X-Auth-Token": SCW_SECRET_KEY, "Content-Type": "application/json"}

@app.route('/api/instances', methods=['GET'])
def list_instances():
    try:
        response = requests.get(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers", headers=HEADERS)
        servers = response.json().get('servers', [])
        summary = []
        for s in servers:
            name = s.get('name', '')
            # FILTRE STRICT : Uniquement les machines de ton groupe 4
            if "gr4" in name.lower():
                # Extraction IP (Multi-format)
                ip_addr = "N/A"
                if s.get('public_ips'): ip_addr = s['public_ips'][0].get('address', "N/A")
                elif s.get('public_ip'): ip_addr = s['public_ip'].get('address', "N/A")
                
                # Calcul Volume
                volumes = s.get('volumes', {})
                total_gb = sum(v.get('size', 0) for v in volumes.values()) // (1000**3)

                summary.append({
                    "name": name,
                    "offre": s.get('commercial_type', "N/A"),
                    "state": s.get('state'),
                    "ip": ip_addr,
                    "volume": f"{total_gb} Go",
                    "id": s.get('id'),
                    "ip_id": s.get('public_ip', {}).get('id') if s.get('public_ip') else None
                })
        return jsonify(summary), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/cleanup-confirm', methods=['POST'])
def cleanup_confirm():
    data = request.json
    server_id, ip_id, name = data.get('id'), data.get('ip_id'), data.get('name')
    # Poweroff + Delete
    requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}/action", json={"action": "poweroff"}, headers=HEADERS)
    time.sleep(20)
    requests.delete(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}", headers=HEADERS)
    if ip_id: requests.delete(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/ips/{ip_id}", headers=HEADERS)
    return jsonify({"status": "success"})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
