<h1 align="center">
  <img src="https://github.com/le-rebours/.github/raw/main/logo/lutice-header.png" alt="LUTICE">
  <br />
  Hackathon 2026<br>
  <sub><em><h6>by STS CNAM 2026</h6></em></sub>
</h1>

## Documentation

* [Cahier des charges](docs/1.CDC.md)

> [!IMPORTANT]
> L'ensemble de la documentation est dans le dossier [./docs](docs/0.INDEX.md) <br>
> N'hésitez pas à consulter la documentation pour accéder à des guides détaillés, des exemples et des informations sur les utilisations avancées.

## Teams Core

| Role                      | Name             |
|---------------------------|------------------|
| Supervisor       | [Benoit Foujols](https://github.com/bfoujols)|
| Dev x   | Clément x Salim |
| Admin x       | Lilou Mohamed Rayan Salim |

---

# 🚀 Lutice - Plateforme d'Orchestration Automatisée

**Lutice** est une solution industrielle permettant le déploiement automatisé d'instances de visioconférence (Greenlight/BigBlueButton). Ce projet repose sur une architecture découplée alliant puissance d'automatisation et interface utilisateur intuitive.

---

## 🏗️ Architecture Technique

Le projet est structuré autour de trois briques majeures :
* **Portail Client :** Développé avec **Symfony**, il gère l'interface utilisateur et les prises de commande.
* **Orchestrateur :** Une API sur mesure développée avec **Flask (Python)** qui reçoit les requêtes et pilote les tâches.
* **Automatisation :** Des playbooks **Ansible** pour le provisioning Cloud (Scaleway) et la configuration logicielle (Docker, Nginx, SSL).

---

## 👥 Organisation de l'Équipe & Gestion de Projet

Pour garantir la **continuité de service** et la **fiabilité du code**, nous avons mis en place une structure en binômes avec redondance (Peer Programming & Code Review).

### 🛠️ Répartition des Pôles
| Pôle | Référents | Mission |
| :--- | :--- | :--- |
| **Frontend & Métier** | Clément & Salim | Développement de l'interface Symfony et logique client. |
| **Infrastructure & Cloud** | Lilou & Mohamed | Provisioning Scaleway et sécurisation réseau. |
| **Orchestration & DevOps** | Rayan & Salim | API Flask et automatisation Ansible. |

**Supervision transverse :** En tant que responsable technique, **Rayan** assure la cohérence globale de l'architecture et l'intégration entre les pôles.

<img src="https://github.com/le-rebours/2026-hack-lutice-gr4/blob/main/docs/trello.png">

---

<img src="https://github.com/le-rebours/2026-hack-lutice-gr4/blob/main/docs/calendirer_teams.png">

---

### 🔄 Méthodologie Agile
Nous appliquons les principes du manifeste Agile pour assurer la flexibilité du projet :
* **Daily Meetings :** * ☀️ **Matin (09h30 - 10h00) :** Planification et levée des blocages.
  * 🌙 **Soir (16h40 - 17h00) :** Restitution, analyse des objectifs atteints ainsi que les points bloquants.
* **Suivi Trello :** Gestion du backlog, définition des **jalons (milestones)** et attribution nominative des tickets.

Trello : [https://trello.com/invite/b/699427d816e652c91553c6ed/ATTIcb56a7c457224a95ce9ca85e92041fc5691A86E3/projet-lutice](url)

---

## 🛠️ Architecture Globale 

<img src="https://github.com/le-rebours/2026-hack-lutice-gr4/blob/main/docs/achitecture_globale.png">

---
## 🧪 Stratégie de Développement : Du POC à l'Industrialisation

Dans une démarche d'ingénierie agile, nous avons structuré le projet en deux phases clés. L'objectif était de valider la viabilité de l'orchestrateur avant de déployer l'infrastructure finale.

---

### 1️⃣ Phase de POC (Proof of Concept)
Avant toute mise en production, nous avons créé un environnement de test local "bac à sable" pour éprouver notre stack.

* **Environnement :** Machine Virtuelle Debian isolée.
* **Validation de l'Orchestrateur :** Cette phase a servi à tester notre script **Flask**. Nous avons pu vérifier que l'API était capable de :
    * Réceptionner des requêtes JSON.
    * Gérer le **multithreading** (lancer Ansible en arrière-plan sans bloquer l'API).
    * Streamer les logs d'exécution en temps réel.
* **Le défi du réseau (NAT) :** Notre VM locale n'étant pas accessible depuis l'Internet public, nous ne pouvions pas recevoir les flux provenant de notre interface Symfony distante.

#### 🛠️ Le rôle pivot de Ngrok (Tunneling)
Pour simuler une connectivité Cloud, nous avons implémenté **Ngrok**.
* **Principe :** Ngrok a créé un tunnel sécurisé exposant notre port `8080` local via une URL publique HTTPS.
* **Résultat :** Cela nous a permis de valider l'intégralité de la chaîne : **Interface Web ➔ Ngrok ➔ Flask (POC) ➔ Ansible.** * **Sécurité :** Ce tunnel nous a permis de tester le comportement de l'orchestrateur face à des requêtes réelles sans ouvrir de ports de manière permanente sur notre réseau local.



---

### 2️⃣ Phase de Mise en Production (Scaleway)
Une fois que le POC a prouvé que Flask pilotait parfaitement Ansible, nous avons industrialisé la solution sur Scaleway.

#### 🛰️ Migration et Mise à l'échelle
* **Déploiement sur Lutice-Master :** L'ensemble de l'arborescence validée en POC a été cloné sur l'instance maître via **Git**.
* **Transition Directe :** En production, nous avons remplacé le tunnel Ngrok par une exposition directe via l'IP publique de l'instance, protégée par un **Security Group** strict.
* **Reverse Proxy :** Nginx a été configuré pour rediriger proprement le trafic web vers l'orchestrateur Flask, assurant une stabilité que Ngrok (outil de test) ne pouvait garantir.

---

### 📈 Comparaison POC vs PRODUCTION

| Caractéristique | Phase POC (Local) | Phase PRODUCTION (Cloud) |
| :--- | :--- | :--- |
| **Hébergement** | VM Debian (VirtualBox/VMware) | Instance Scaleway (Lutice-Master) |
| **Orchestrateur** | Flask en mode Debug | Flask en mode Production |
| **Connectivité** | **Tunnel Ngrok** (Exposition temporaire) | IP Publique + Nginx (Stable & Fixe) |
| **Cible Ansible** | Serveurs locaux / Instances de test | Instances dynamiques Scaleway |
| **Sécurité** | Accès restreint par Ngrok | Security Groups & Filtrage IP |

---

## 🔗 Interconnexion et Flux de Production (End-to-End)

La force du projet Lutice réside dans l'intégration invisible des trois pôles techniques. En production, nous avons réussi à créer une chaîne totalement automatisée où l'intervention humaine est réduite à la simple supervision.

### 🔄 Le Cycle de Déploiement Automatisé
Lorsqu'un client commande une instance, le flux suivant se déclenche sans aucune action manuelle de l'administrateur :

1.  **Saisie (Pôle Dev/Symfony) :** L'utilisateur remplit le formulaire (Nom, Email, Offre). Symfony valide les données et les transmet via une requête sécurisée à l'orchestrateur.
2.  **Réception (Pôle Orchestration/Flask) :** L'orchestrateur Flask réceptionne les paramètres, prépare les variables d'environnement et instancie un thread dédié.
3.  **Exécution (Pôle Infra/Ansible) :** Ansible reçoit "l'ordre" et lance la recette complète :
    * Provisioning de l'instance chez **Scaleway**.
    * Installation de **Docker** et des conteneurs applicatifs.
    * Configuration du Reverse Proxy **Nginx** et génération du certificat **SSL**.
4.  **Finalisation :** L'URL du service prêt à l'emploi est générée automatiquement.

> **"Zero-Touch Administration" :** Notre rôle se limite désormais à la lecture des logs via l'interface de streaming. L'orchestrateur transforme une tâche complexe de 30 minutes en un processus autonome de quelques minutes.



---

## 📊 Supervision et Observabilité (Pôle Monitoring)

Pour garantir la haute disponibilité de nos services, nous avons intégré une stack complète de monitoring (Prometheus & Grafana). Cette étape permet de passer d'un déploiement aveugle à une infrastructure sous contrôle permanent.

### 🤖 Automatisation et Limites Actuelles
Dans notre "recette" Ansible, nous avons automatisé l'installation technique du monitoring :
1.  **Côté Client :** Ansible installe et lance automatiquement le conteneur **Docker Node Exporter** sur chaque nouvelle instance. Ce conteneur expose les métriques de santé du serveur.
2.  **Côté Master :** L'instance principale héberge **Grafana** et **Prometheus** sous Docker.

> **⚠️ Note sur l'interconnexion :** Dans cette version actuelle du projet, la déclaration de la nouvelle cible dans Prometheus nécessite une **action manuelle**. Une fois l'instance client créée, nous devons renseigner son adresse IP dans le fichier de configuration de Prometheus (`prometheus.yml`) sur le Master pour que le flux de données soit activé.



### 📈 Visualisation sur Grafana
Une fois l'IP renseignée, les données remontent instantanément sur nos tableaux de bord :
* **Suivi en temps réel :** CPU, RAM, et débit réseau de l'instance de base et des instances clients.
* **Interface Centralisée :** Un seul point d'entrée pour surveiller l'ensemble du parc déployé.

---

## 🚀 Perspectives d'Évolution (V2)
Pour rendre le projet 100% autonome ("Full Automation"), la prochaine étape consisterait à implémenter le **Service Discovery** de Prometheus. Cela permettrait à l'orchestrateur Flask d'injecter automatiquement l'IP de la nouvelle instance dans Prometheus via une API ou un fichier JSON dynamique, supprimant ainsi la dernière étape manuelle du processus.

---


### Bilan

## 🚩 Analyse des Points Bloquants et Retours d'Expérience

Le développement de ce POC (Proof of Concept) a été riche en enseignements. Nous avons identifié quatre limites majeures qui constituent nos principaux axes d'amélioration pour une future version industrielle.

### 1. Gestion du DNS (Domaines Personnalisés)
* **Problématique :** Nous souhaitions que chaque instance client soit accessible via un nom de domaine propre (ex: `client1.lutice.fr`).
* **Point bloquant :** L'automatisation de la création d'enregistrements DNS (Type A) via l'API de notre registraire s'est avérée complexe à intégrer dans le temps imparti. 
* **Solution de secours :** Pour ce POC, les instances sont accessibles directement via leur **IP publique**. La mise en place d'un serveur DNS faisant autorité ou l'utilisation d'une API comme Cloudflare reste une priorité pour la V2.

### 2. Limites de Personnalisation par Client
* **Problématique :** Nous souhaitions offrir une interface entièrement personnalisée (couleurs, thèmes, textes) pour chaque instance.
* **Point bloquant :** La modification dynamique du code source à l'intérieur des conteneurs applicatifs (Greenlight/BBB) via Ansible s'est révélée risquée pour la stabilité du service.
* **Solution retenue :** Nous avons priorisé la **stabilité**. La personnalisation actuelle se limite aux éléments externes (logos via variables) afin de garantir un déploiement 100% fonctionnel.

### 3. Gestion de Projet et Maturité de l'Équipe
* **Problématique :** Coordination des flux de travail entre les différents pôles techniques en début de projet.
* **Point bloquant :** Une répartition des rôles manquant de précision initiale a engendré une dette technique, causant un retard sur les premiers jalons.
* **Mesures correctives :** * Instauration de **Daily Meetings** rigoureux (09h30 et 16h40).
    * Utilisation intensive de **Trello** pour le suivi des tickets.
    * Adoption du **Pair Programming** (binômes) pour résoudre les points critiques.

### 4. Supervision Semi-Automatisée (IP Manuelle)
* **Problématique :** L'objectif était d'avoir un monitoring "Zero-Touch" totalement autonome.
* **Point bloquant :** Si l'agent (**Node Exporter**) est installé automatiquement, son intégration au tableau de bord central reste manuelle.

---

## 📊 Supervision et Observabilité (Pôle Monitoring)

Pour garantir la haute disponibilité de nos services, nous avons intégré une stack complète de monitoring (**Prometheus & Grafana**). 

### 🤖 Automatisation et Limites Actuelles
Dans notre "recette" Ansible, nous avons automatisé l'installation technique du monitoring :
1. **Côté Client :** Ansible installe et lance automatiquement le conteneur **Docker Node Exporter**.
2. **Côté Master :** L'instance principale héberge **Grafana** et **Prometheus** sous Docker.

> **⚠️ Note sur l'interconnexion :** Dans cette version, la déclaration de la nouvelle cible dans Prometheus nécessite une **action manuelle**. Il faut renseigner l'adresse IP de l'instance client dans le fichier `prometheus.yml` sur le Master.

### 📈 Visualisation sur Grafana
Une fois l'IP renseignée, les données remontent instantanément :
* **Suivi en temps réel :** CPU, RAM, et débit réseau du Master et des clients.
* **Interface Centralisée :** Un seul point d'entrée pour surveiller l'ensemble du parc.

---

## 🚀 Perspectives d'Évolution (V2)
1. **Automatisation DNS :** Couplage avec une API DNS pour générer des sous-domaines automatiquement.
2. **Full Monitoring :** Implémentation du **Service Discovery** de Prometheus pour supprimer l'ajout manuel d'IP.
3. **Orchestration Avancée :** Injecter dynamiquement les certificats SSL Let's Encrypt via le DNS Challenge.
* **
