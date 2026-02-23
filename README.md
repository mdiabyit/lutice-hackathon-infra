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



Trello : [https://trello.com/invite/b/699427d816e652c91553c6ed/ATTIcb56a7c457224a95ce9ca85e92041fc5691A86E3/projet-lutice](url)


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
  * 🌙 **Soir (16h40 - 17h00) :** Restitution et analyse des objectifs atteints.
* **Suivi Trello :** Gestion du backlog, définition des **jalons (milestones)** et attribution nominative des tickets.

---

## 🛠️ Architecture Globale 

<img src="https://github.com/le-rebours/2026-hack-lutice-gr4/blob/main/docs/achitecture_globale.png">

---

## 🧪 Stratégie de Développement : Du POC à la Production

Dans une démarche d'ingénierie agile, nous avons séparé le cycle de vie du projet en deux phases distinctes : une phase de prototypage local (POC) et une phase d'industrialisation sur le Cloud (Production).

---

### 1️⃣ Phase de POC (Proof of Concept)
Avant de mobiliser des ressources sur Scaleway, nous avons validé notre stack technique dans un environnement local maîtrisé.

* **Environnement :** Machine Virtuelle Debian (Nœud de contrôle).
* **Objectif :** Vérifier l'interopérabilité entre l'interface Symfony (Frontend) et l'orchestrateur Flask (Backend) sans dépendre d'une infrastructure distante coûteuse.
* **Le défi du réseau :** Notre VM locale n'avait pas d'IP publique, rendant impossible la réception des requêtes (Webhooks) envoyées par Symfony.

#### 🛠️ Utilisation de Ngrok (Tunneling)
Pour pallier l'absence d'IP publique, nous avons implémenté **Ngrok**. 
* **Principe :** Ngrok crée un tunnel sécurisé entre notre port local `8080` et un point d'accès public sur leurs serveurs.
* **Avantage :** Cela nous a permis d'obtenir une URL HTTPS temporaire (ex: `https://lutice-api.ngrok.app`) à renseigner dans Symfony.
* **Résultat :** Nous avons pu tester le déclenchement des playbooks Ansible en temps réel depuis une machine distante comme si nous étions en production.



---

### 2️⃣ Phase de Mise en Production (Scaleway)
Une fois le workflow validé, nous avons procédé à la migration vers l'infrastructure cible chez Scaleway.

#### 🛰️ Migration de l'Architecture
* **Synchronisation via Git :** L'intégralité de l'arborescence (Playbooks, Rôles, Scripts Python) a été transférée sur l'instance **Lutice-Master** via notre dépôt distant.
* **Élimination de Ngrok :** En production, l'instance dispose d'une IP publique fixe. Nous avons configuré Nginx en tant que **Reverse Proxy** pour rediriger le flux du port `80` vers notre orchestrateur Flask sur le port `8080`.

#### 🛡️

* **
