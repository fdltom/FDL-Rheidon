# Rheidon+ Wallbox — intégration Home Assistant

Intégration **custom_component** pour les bornes de recharge **Rheidon+** (ex. WB500-7K2-C-EU),
via l'API cloud officielle `api.rheidon-tech.com` (l'OCPP n'est pas supporté par le firmware).
Configuration par l'interface HA (pas de YAML, pas de daemon externe).

## Ce que ça crée

Un appareil **Borne Rheidon** avec :

| Entité | Type | Détail |
|---|---|---|
| En ligne | `binary_sensor` | connectivité |
| En charge | `binary_sensor` | en cours de charge |
| Statut | `sensor` | Disponible / En charge / Défaut… |
| Puissance | `sensor` | kW |
| Tension | `sensor` | V |
| Énergie | `sensor` | kWh (total_increasing → compatible tableau de bord Énergie) |
| Charge | `switch` | **démarrer / arrêter** la charge |
| Ampérage de charge | `number` | curseur **6–32 A** |
| Verrou pistolet | `button` | verrouille le pistolet |
| Antivol | `button` | bascule l'antivol |

## Installation

1. Copie le dossier **`rheidon`** (celui-ci) dans la config de Home Assistant :

   ```
   /config/custom_components/rheidon/
   ```

   (Via l'add-on **File editor**/**Samba**/**Studio Code Server**. Le dossier `custom_components`
   se crée s'il n'existe pas. Au final tu dois avoir `/config/custom_components/rheidon/manifest.json`.)

2. **Redémarre** Home Assistant (Réglages → Système → Redémarrer).

3. **Réglages → Appareils et services → Ajouter une intégration** → cherche **« Rheidon »**.

4. Saisis l'**email** + **mot de passe** de ton compte Rheidon+. L'intégration se connecte,
   détecte ta borne et crée l'appareil + les entités.

## Mise à jour de l'intervalle

Réglages → Appareils et services → **Rheidon** → **Configurer** → intervalle de rafraîchissement
(défaut : 30 s).

## Notes

- Les identifiants sont stockés par HA comme pour toute intégration cloud (dans `.storage`).
- L'ampérage est « optimiste » : la borne ne renvoie pas la consigne, l'entité mémorise la
  dernière valeur envoyée (restaurée au redémarrage).
- L'intégration imite le User-Agent de l'app (sinon le pare-feu de l'API coupe la connexion).

## Dépannage

| Symptôme | Piste |
|---|---|
| « Email ou mot de passe incorrect » | Vérifie les identifiants de l'app Rheidon+. |
| « Impossible de joindre l'API » | Pas d'accès internet, ou l'API a changé de comportement. Voir les logs HA (`custom_components.rheidon`). |
| Entités `indisponible` | La borne est hors-ligne côté cloud, ou l'API ne répond plus. |
| Les commandes ne font rien | Regarde les logs HA au moment du clic (une erreur API y apparaît). |
