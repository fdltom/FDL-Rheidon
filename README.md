# Rheidon+ Wallbox — intégration Home Assistant

Intégration **custom_component** pour les bornes de recharge **Rheidon+** (ex. `WB500-7K2-C-EU`),
via l'API cloud officielle `api.rheidon-tech.com`. Configuration par l'interface (pas de YAML).

> L'OCPP n'est pas supporté par le firmware de ces bornes (les commandes `ocpp/*` sont acceptées
> mais sans effet) ; cette intégration passe donc par l'API cloud de l'app mobile.

## Installation via HACS

1. HACS → menu **⋮** → **Dépôts personnalisés**.
2. Dépôt : `fdltom/FDL-Rheidon` — Type : **Intégration** → **Ajouter**.
3. Cherche **« Rheidon+ Wallbox »** dans HACS → **Télécharger**.
4. **Redémarre** Home Assistant.
5. **Réglages → Appareils et services → Ajouter une intégration → « Rheidon »**.

## Installation manuelle

Copie `custom_components/rheidon/` dans `/config/custom_components/`, redémarre HA, puis ajoute l'intégration.

## Configuration (à l'ajout)

- **Email / mot de passe** du compte Rheidon+
- **Intervalle de rafraîchissement** (défaut 30 s)
- **Ampérage par défaut** et **maximum** (6–32 A)
- **Adresse de Home Assistant** (optionnel, pour info)
- **Choix de la borne** si plusieurs sont liées au compte

Réglages modifiables ensuite via **Configurer**.

## Entités créées

Un appareil **Borne Rheidon** avec :

| Entité | Type | Détail |
|---|---|---|
| En ligne | `binary_sensor` | connectivité |
| En charge | `binary_sensor` | charge en cours |
| Statut | `sensor` | Disponible / En charge / Défaut… |
| Puissance | `sensor` | kW |
| Tension | `sensor` | V |
| Énergie | `sensor` | kWh (total_increasing → tableau Énergie) |
| Dernière connexion | `sensor` | diagnostic |
| Charge | `switch` | démarrer / arrêter |
| Ampérage de charge | `number` | 6–32 A |
| Verrou pistolet / Antivol | `button` | actions |

## Notes

- Les identifiants sont stockés par HA comme pour toute intégration cloud.
- L'ampérage est optimiste (la borne ne renvoie pas la consigne) : la dernière valeur envoyée est mémorisée.
- L'intégration imite le User-Agent de l'app (sinon le pare-feu de l'API coupe la connexion).

## Avertissement

Projet d'interopérabilité non affilié à Rheidon. Utilise l'API non documentée de l'app, qui peut
changer sans préavis. Fourni tel quel.
