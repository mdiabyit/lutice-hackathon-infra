import requests
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# CONFIGURATION
SCW_SECRET_KEY = "5bb07f59-bc51-4dbe-95c5-1357e668a2e6"
PROJECT_ID = "d6f12197-9fea-4d34-9dce-99929ada13de"
ZONE = "fr-par-1"
TARGET_IP = "51.158.73.2" 

HEADERS = {
    "X-Auth-Token": SCW_SECRET_KEY,
    "Content-Type": "application/json"
}

@app.route('/api/secure-lerebours', methods=['POST'])
def secure_server():
    try:
        # 1. Création du Security Group "Lutice-Firewall"
        sg_payload = {
            "name": "lutice-firewall-gr4",
            "project": PROJECT_ID,
            "inbound_default_policy": "drop",  # BLOQUE TOUT PAR DÉFAUT
            "outbound_default_policy": "accept",
            "stateful": True
        }
        
        sg_res = requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/security_groups", 
                               json=sg_payload, headers=HEADERS)
        
        if sg_res.status_code not in [201, 200, 409]: # 409 = déjà existant
            return jsonify({"error": "Impossible de créer le groupe de sécurité"}), 400
        
        sg_id = sg_res.json().get('security_group', {}).get('id')

        # 2. Ajout des règles d'autorisation (22, 80, 443, 9100)
        ports = [22, 80, 443, 9100]
        for port in ports:
            rule_payload = {
                "action": "accept",
                "direction": "inbound",
                "ip_range": "0.0.0.0/0",
                "protocol": "TCP",
                "dest_port_from": port
            }
            requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/security_groups/{sg_id}/rules", 
                          json=rule_payload, headers=HEADERS)

        # 3. Récupération de l'ID du serveur pour lui appliquer le groupe
        servers_res = requests.get(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers", headers=HEADERS)
        servers = servers_res.json().get('servers', [])
        server_id = next((s['id'] for s in servers if s.get('public_ip', {}).get('address') == TARGET_IP), None)

        if server_id:
            # Application du groupe au serveur
            update_res = requests.patch(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}", 
                                       json={"security_group": {"id": sg_id}}, headers=HEADERS)
            return jsonify({"status": "Success", "message": f"Ports {ports} ouverts pour {TARGET_IP}"}), 200
        
        return jsonify({"status": "error", "message": "Serveur non trouvé via l'IP"}), 404

    except Exception as e:
        return jsonify({"status": "exception", "error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)
