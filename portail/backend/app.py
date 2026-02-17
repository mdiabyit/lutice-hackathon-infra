import re
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION SCALEWAY ---
SCW_SECRET_KEY = "5bb07f59-bc51-4dbe-95c5-1357e668a2e6"
PROJECT_ID = "d6f12197-9fea-4d34-9dce-99929ada13de"
ZONE = "fr-par-1"
GROUPE_NUM = "4" 
DOMAIN = "lutice.com"

OFFRES = {
    "start2": "PLAY2-NANO", # Forfait 50 Go
    "start3": "PLAY2-PICO"  # Forfait 200 Go
}

HEADERS = {
    "X-Auth-Token": SCW_SECRET_KEY,
    "Content-Type": "application/json"
}

def validate_client_data(data):
    """Validation F-PORT-03 : format email et nom client"""
    client_name = data.get('clientName', '')
    client_email = data.get('clientEmail', '')
    if not re.match(r"^[a-z0-9-]{3,30}$", client_name):
        return False, "Nom client invalide (3-30 caractères, minuscules/chiffres/tirets)."
    if not re.match(r"[^@]+@[^@]+\.[^@]+", client_email):
        return False, "Format de l'adresse email invalide."
    return True, None

def create_dns_record(client_name, ip_address):
    """Crée l'enregistrement DNS A sur Scaleway"""
    dns_payload = {
        "changes": [{
            "add": {
                "records": [{
                    "data": ip_address,
                    "name": client_name, # crée lerebours.lutice.com
                    "priority": 0,
                    "ttl": 3600,
                    "type": "A"
                }]
            }
        }]
    }
    dns_res = requests.patch(
        f"https://api.scaleway.com/dns/v1/zones/{DOMAIN}/records",
        json=dns_payload,
        headers=HEADERS
    )
    return dns_res.status_code in [200, 201]

# --- 1. LISTER TOUTES LES INSTANCES ---
@app.route('/api/instances', methods=['GET'])
def list_instances():
    response = requests.get(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers", headers=HEADERS)
    if response.status_code == 200:
        servers = response.json().get('servers', [])
        summary = [{"name": s['name'], "id": s['id'], "state": s['state'],
                    "ip": s.get('public_ip', {}).get('address') if s.get('public_ip') else "N/A",
                    "tags": s.get('tags', [])} for s in servers]
        return jsonify(summary), 200
    return jsonify({"status": "error", "message": response.text}), 400

# --- 2. SOUSCRIPTION AVEC DNS ---
@app.route('/api/subscribe', methods=['POST'])
def subscribe():
    data = request.json
    is_valid, error_msg = validate_client_data(data)
    if not is_valid: return jsonify({"status": "error", "message": error_msg}), 400

    client_name = data.get('clientName')
    offer_type = data.get('offerType', 'start2')
    commercial_type = OFFRES.get(offer_type, "PLAY2-NANO")
    instance_name = f"lutice-gl-gr{GROUPE_NUM}-{client_name}"

    payload = {
        "name": instance_name, "project": PROJECT_ID, "commercial_type": commercial_type,
        "image": "ubuntu_jammy", "enable_ipv6": True,
        "tags": ["lutice", f"grouphack:{GROUPE_NUM}", f"client:{client_name}", f"offer:{offer_type}"]
    }
    
    response = requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers", json=payload, headers=HEADERS)
    
    if response.status_code == 201:
        server_data = response.json()['server']
        server_id = server_data['id']
        ip_address = server_data.get('public_ip', {}).get('address')
        
        dns_status = "En attente d'IP"
        if ip_address and ip_address != "0.0.0.0":
            if create_dns_record(client_name, ip_address):
                dns_status = f"DNS créé: {client_name}.{DOMAIN}"

        return jsonify({
            "status": "provisioning", 
            "server_id": server_id, 
            "instance_name": instance_name,
            "dns": dns_status,
            "message": f"Instance {commercial_type} créée."
        }), 201
        
    return jsonify({"status": "error", "message": response.text}), 400

# --- 3. STATUT AVEC AUTO-START ET AUTO-DNS ---
@app.route('/api/status/<server_id>', methods=['GET'])
def get_status(server_id):
    response = requests.get(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}", headers=HEADERS)
    if response.status_code != 200:
        return jsonify({"status": "error", "message": "Serveur introuvable"}), 404

    server_data = response.json().get('server', {})
    state = server_data.get('state')
    ip_address = server_data.get('public_ip', {}).get('address') if server_data.get('public_ip') else None

    # Récupération du nom client depuis les tags pour le DNS
    client_tag = next((t for t in server_data.get('tags', []) if t.startswith("client:")), None)
    client_name = client_tag.split(":")[1] if client_tag else None

    # 1. Si l'instance est arrêtée, on démarre
    if state == "stopped":
        requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}/action",
                      json={"action": "poweron"}, headers=HEADERS)
        return jsonify({"status": "starting", "ip": None, "message": "Démarrage automatique lancé"}), 200

    # 2. Si l'instance est running mais le DNS n'est peut-être pas encore fait
    if state == "running" and ip_address and client_name:
        # On tente de créer/mettre à jour le DNS par précaution
        create_dns_record(client_name, ip_address)

    return jsonify({
        "status": state,
        "ip": ip_address,
        "url": f"http://{client_name}.{DOMAIN}" if client_name else None
    }), 200

# --- 4. ARRÊT & 5. SUPPRESSION ---
@app.route('/api/stop/<server_id>', methods=['POST'])
def stop_server(server_id):
    res = requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}/action",
                        json={"action": "poweroff"}, headers=HEADERS)
    return (jsonify({"status": "stopping"}), 200) if res.status_code == 202 else (jsonify({"error": res.text}), 400)

@app.route('/api/terminate/<server_id>', methods=['DELETE'])
def terminate_server(server_id):
    res = requests.delete(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}", headers=HEADERS)
    return (jsonify({"status": "deleted"}), 200) if res.status_code == 204 else (jsonify({"error": res.text}), 400)

if __name__ == '__main__':
    print(f"🚀 Orchestrateur LUTICE (Groupe {GROUPE_NUM}) prêt")
    app.run(debug=True, port=5000)
