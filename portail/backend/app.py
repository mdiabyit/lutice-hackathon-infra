from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION SCALEWAY ---
SCW_ACCESS_KEY = "SCW7XA6CAKZP75X0M0T4"
SCW_SECRET_KEY = "5bb07f59-bc51-4dbe-95c5-1357e668a2e6"
PROJECT_ID = "d6f12197-9fea-4d34-9dce-99929ada13de"
ZONE = "fr-par-1"

OFFRES = {
    "start2": "PLAY2-NANO",
    "start3": "PLAY2-PICO" 
}

HEADERS = {
    "X-Auth-Token": SCW_SECRET_KEY,
    "Content-Type": "application/json"
}

# --- ROUTE 1 : SOUSCRIPTION ---
@app.route('/api/subscribe', methods=['POST'])
def subscribe():
    data = request.json
    client_name = data.get('clientName')
    offer_type = data.get('offerType', 'start2')
    
    if not client_name:
        return jsonify({"status": "error", "message": "Nom du client manquant"}), 400

    commercial_type = OFFRES.get(offer_type, "PLAY2-NANO")

    payload = {
        "name": f"lutice-{client_name}",
        "project": PROJECT_ID,
        "commercial_type": commercial_type,
        "image": "ubuntu_jammy",
        "enable_ipv6": True,
        "tags": ["lutice", f"client:{client_name}", f"offer:{offer_type}"]
    }
    
    response = requests.post(
        f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers",
        json=payload,
        headers=HEADERS
    )
    
    if response.status_code == 201:
        server_id = response.json()['server']['id']
        return jsonify({
            "status": "provisioning", 
            "server_id": server_id,
            "message": f"Instance {commercial_type} créée."
        }), 201
    else:
        return jsonify({"status": "error", "message": response.text}), 400

# --- ROUTE 2 : STATUT & IP ---
@app.route('/api/status/<server_id>', methods=['GET'])
def get_status(server_id):
    response = requests.get(
        f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}",
        headers=HEADERS
    )
    
    if response.status_code != 200:
        return jsonify({"status": "error", "message": "Serveur introuvable"}), 404

    server_data = response.json().get('server', {})
    state = server_data.get('state')
    public_ip = server_data.get('public_ip', {}).get('address') if server_data.get('public_ip') else None
    
    if state == 'stopped':
        requests.post(
            f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}/action",
            json={"action": "poweron"},
            headers=HEADERS
        )
        return jsonify({"status": "starting", "ip": None}), 200

    return jsonify({"status": state, "ip": public_ip}), 200

# --- ROUTE 3 : ARRÊT ---
@app.route('/api/stop/<server_id>', methods=['POST'])
def stop_server(server_id):
    response = requests.post(
        f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}/action",
        json={"action": "poweroff"},
        headers=HEADERS
    )
    
    if response.status_code == 202:
        return jsonify({"status": "stopping", "message": "Arrêt en cours."}), 200
    else:
        return jsonify({"status": "error", "message": response.text}), 400

# --- NOUVELLE ROUTE : SUPPRESSION ---
@app.route('/api/terminate/<server_id>', methods=['DELETE'])
def terminate_server(server_id):
    """ Supprime l'instance, ses volumes et son IP pour libérer le quota """
    # Scaleway nécessite que le serveur soit éteint pour être supprimé via DELETE direct, 
    # ou bien on utilise l'action 'terminate'.
    response = requests.delete(
        f"https://api.scaleway.com/instance/v1/zones/{ZONE}/servers/{server_id}",
        headers=HEADERS
    )
    
    # 204 signifie 'No Content', c'est la réponse standard de Scaleway pour une suppression réussie
    if response.status_code == 204:
        return jsonify({"status": "deleted", "message": "Quota libéré avec succès."}), 200
    else:
        return jsonify({"status": "error", "message": response.text}), response.status_code

if __name__ == '__main__':
    print("Orchestrateur LUTICE démarré sur le port 5000")
    app.run(debug=True, port=5000)
