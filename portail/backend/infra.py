import requests

# CONFIGURATION DU GROUPE 4
HEADERS = {
    "X-Auth-Token": "5bb07f59-bc51-4dbe-95c5-1357e668a2e6",
    "Content-Type": "application/json"
}
PROJECT_ID = "d6f12197-9fea-4d34-9dce-99929ada13de"
ZONE = "fr-par-1"

# /!\ DEMANDE À 'D' SA CLÉ PUBLIQUE (elle ressemble à ssh-ed25519 AAA... ou ssh-rsa AAA...)
SSH_KEY_D = "COPIE_LA_CLE_PUBLIQUE_DE_D_ICI"

def config_la_totale():
    print("--- 1. Configuration du Security Group ---")
    sg_payload = {
        "name": "lutice-sg4-default",
        "project": PROJECT_ID,
        "inbound_default_policy": "drop",  # Sécurité : on bloque tout par défaut
        "outbound_default_policy": "accept"
    }
    sg_res = requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/security_groups", json=sg_payload, headers=HEADERS)
    sg_id = sg_res.json().get('security_group', {}).get('id')
    print(f"ID du Security Group : {sg_id}")

    print("\n--- 2. Ouverture des ports (22, 80, 443) ---")
    ports = [22, 80, 443]
    for port in ports:
        rule = {
            "action": "accept",
            "direction": "inbound",
            "protocol": "TCP",
            "dest_port_range": str(port)
        }
        requests.post(f"https://api.scaleway.com/instance/v1/zones/{ZONE}/security_groups/{sg_id}/rules", json=rule, headers=HEADERS)
        print(f"Port {port} ouvert en entrée.")

    print("\n--- 3. Ajout de la clé SSH de D au projet ---")
    key_payload = {
        "name": "key-ansible-d",
        "public_key": SSH_KEY_D,
        "project_id": PROJECT_ID
    }
    key_res = requests.post("https://api.scaleway.com/iam/v1alpha1/ssh-keys", json=key_payload, headers=HEADERS)
    print(f"Statut clé SSH : {key_res.status_code} (OK si 201)")

if __name__ == "__main__":
    config_la_totale()
