from flask import Flask, request, jsonify
import subprocess
import os
import threading
import sys

app = Flask(__name__)

# --- CONFIGURATION ---
BASE_DIR = "/root/ansible"
PLAYBOOK = "/root/ansible/playbooks/site.yml"
INVENTORY = "/root/ansible/inventory/hosts.yml"
IP_FILE = "/tmp/last_scw_ip.txt"  # Fichier écrit par Ansible (tâche 2)
PORT_API = 8080

def run_ansible(cmd, name):
    """
    Exécute le playbook Ansible dans un thread séparé.
    Récupère l'IP générée et affiche l'URL finale .nip.io dans le log.
    """
    print(f"\n🚀 [THREAD] Lancement du déploiement pour : {name}")
    
    try:
        # Configuration de l'environnement pour éviter les blocages SSH
        env = os.environ.copy()
        env["ANSIBLE_HOST_KEY_CHECKING"] = "False"
        env["PYTHONUNBUFFERED"] = "1"

        # Exécution du processus
        process = subprocess.run(
            cmd, 
            cwd=BASE_DIR, 
            capture_output=True, 
            text=True, 
            env=env
        )

        # Affichage des logs Ansible dans le flux de sortie (flask.log)
        print(f"--- DETAILED ANSIBLE OUTPUT FOR {name} ---")
        print(process.stdout)
        if process.stderr:
            print(f"DEBUG STDERR: {process.stderr}")
        
        # --- RÉCUPÉRATION DE L'IP DE L'INSTANCE ---
        client_ip = None
        if os.path.exists(IP_FILE):
            with open(IP_FILE, "r") as f:
                client_ip = f.read().strip()

        print(f"\n--- RÉSULTAT DU DÉPLOIEMENT : {name} ---")

        if client_ip:
            # Construction de l'URL personnalisée demandée
            final_url = f"https://{name}.{client_ip}.nip.io/"
            
            # Vérification du succès (on ignore l'erreur Rails si le reste est OK)
            if "FAILED!" in process.stdout and "No such container" in process.stdout:
                print(f"⚠️  Note : Erreur mineure de personnalisation (Rails), mais l'infrastructure est prête.")
                print(f"✅  SUCCÈS PARTIEL - URL : {final_url}")
            elif process.returncode == 0:
                print(f"✅  SUCCÈS TOTAL - URL : {final_url}")
            else:
                print(f"❌  ÉCHEC - Le déploiement a rencontré une erreur critique.")
        else:
            print(f"❌  ERREUR - Impossible de récupérer l'IP du serveur Scaleway.")

        print(f"--- FIN DU DÉPLOIEMENT POUR {name} ---\n")

    except Exception as e:
        print(f"💥 [CRASH SYSTEME] Erreur dans le thread : {str(e)}")

@app.route('/deploy', methods=['POST'])
def deploy():
    # Récupération des données (JSON ou Formulaire)
    data = request.get_json(silent=True) or request.form
    
    # Nettoyage des données entrantes
    name = data.get('client_name', '').strip().lower().replace(' ', '-')
    email = data.get('client_email', '').strip()
    offre = data.get('offre') or 'small'
    logo = data.get('logo_url') or ""

    if not name or not email:
        return jsonify({"error": "Données incomplètes (name ou email manquant)"}), 400

    # On nettoie le fichier IP temporaire pour éviter de lire l'IP du déploiement précédent
    if os.path.exists(IP_FILE):
        os.remove(IP_FILE)

    print(f"\n📩 [RECU] Requête reçue pour : {name} ({email})")

    # Commande Ansible avec les variables
    extra_vars = f"api_nom={name} api_mail={email} api_offre={offre} client_logo_url={logo}"
    cmd = ["ansible-playbook", "-i", INVENTORY, PLAYBOOK, "--extra-vars", extra_vars]

    # Lancement du thread pour ne pas bloquer la réponse HTTP
    thread = threading.Thread(target=run_ansible, args=(cmd, name))
    thread.start()

    return jsonify({
        "status": "Accepted",
        "message": f"Orchestration lancée pour {name}",
        "info": "Consultez le log flask.log pour l'URL finale."
    }), 202

if __name__ == '__main__':
    print(f"--- API LEREBOURS ORCHESTRATOR ---")
    print(f"Serveur écoute sur le port {PORT_API}...")
    app.run(host='0.0.0.0', port=PORT_API, debug=False)
