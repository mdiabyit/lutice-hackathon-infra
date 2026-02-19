from flask import Flask, request, jsonify
import subprocess
import os
 
app = Flask(__name__)
 
# CONFIGURATION
BASE_DIR = "/home/user/ansible"
PLAYBOOK = "/home/user/ansible/playbooks/site.yml"
INVENTORY = "/home/user/ansible/inventory/hosts.yml"
IP_FILE = "/tmp/last_scw_ip.txt"
PORT_API = 8080
 
@app.route('/deploy', methods=['POST'])
def deploy():
    data = request.get_json(silent=True) or request.values
    name = data.get('client_name', '').strip().lower()
    email = data.get('client_email', '').strip()
    offre = data.get('offre') or 'small'
    logo = data.get('logo_url') or ""
 
    if not name or not email:
        return jsonify({"error": "Données incomplètes"}), 400
 
    if os.path.exists(IP_FILE):
        os.remove(IP_FILE)
 
    print(f"\n🚀 [COMMANDE] Client: {name} | Offre: {offre}")
 
    # Passage des variables à Ansible
    extra_vars = f"api_nom={name} api_mail={email} api_offre={offre} client_logo_url={logo}"
    cmd = ["ansible-playbook", "-i", INVENTORY, PLAYBOOK, "--extra-vars", extra_vars]
 
    try:
        env = os.environ.copy()
        result = subprocess.run(cmd, cwd=BASE_DIR, capture_output=True, text=True, env=env)
 
        if result.returncode != 0:
            print(f"❌ Erreur Ansible :\n{result.stdout}\n{result.stderr}")
            return jsonify({"error": "Erreur Ansible", "details": result.stdout + result.stderr}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500
 
    new_ip = "INCONNUE"
    if os.path.exists(IP_FILE):
        with open(IP_FILE, "r") as f:
            new_ip = f.read().strip()
 
    url_finale = f"https://{name}.{new_ip}.nip.io"
    print(f"✅ [SUCCÈS] Livraison : {url_finale}")
 
    return jsonify({
        "status": "Success",
        "client": name,
        "ip_serveur": new_ip,
        "url_dacces": url_finale
    }), 200
 
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT_API, debug=False)

