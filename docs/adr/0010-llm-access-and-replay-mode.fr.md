---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Accès au LLM : modèle réel par configuration, mode replay pour la CI et la démonstration

## Contexte et problème

L'évaluateur doit construire et lancer le système sans aucune étape manuelle, et l'équipe enseignante fixe la configuration d'IA pour la compétition finale (PROYECTO_FINAL.pdf, p. 9). Les tests en CI ne doivent dépendre ni d'une clé payante ni d'une réponse non déterministe.

## Facteurs de décision

- Aucun identifiant nécessaire pour démarrer le système et lancer la CI.
- Le fournisseur, le point d'accès, le modèle et la clé changent par les variables d'environnement seulement.
- Les mesures doivent venir de vraies réponses du modèle.

## Options envisagées

- Modèle réel seulement
- Modèle réel plus un mode replay avec des réponses enregistrées
- Modèle ouvert local seulement

## Décision

Option retenue : « Modèle réel plus un mode replay avec des réponses enregistrées », parce que c'est la seule option qui satisfait à la fois le parcours de l'évaluateur et des tests déterministes ; le replay sert à la CI et à la démonstration seulement, et chaque mesure de l'évaluation vient d'exécutions réelles.

### Conséquences

- Bien, parce que changer de modèle ne demande que des variables d'environnement (montré avec 2 modèles à l'étape H7).
- Mauvais, parce que les enregistrements deviennent obsolètes quand les prompts ou les outils changent et doivent être régénérés.

### Confirmation

Sans identifiant défini, la commande de démarrage exécute le scénario de démonstration en mode replay (étape H7). Le protocole d'évaluation indique que les réponses rejouées ne sont jamais mesurées. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### Modèle réel seulement

- Bien, parce que : rien à construire.
- Mauvais, parce que : contredit « sans intervention manuelle » ; CI instable.

### Modèle réel plus un mode replay avec des réponses enregistrées

- Bien, parce que : la CI et la démonstration tournent sans identifiants et restent déterministes.
- Mauvais, parce que : environ 3 h (étape H7) ; des enregistrements à rafraîchir.

### Modèle ouvert local seulement

- Bien, parce que : aucun identifiant du tout.
- Mauvais, parce que : téléchargement lourd ; appel d'outils plus faible.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T11. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : NFR-OPS-02, FR-EVAL-01, NFR-OPS-03 (référence de l'étape C1, `requirements/requirements.yaml`). NFR-OPS-02 a été reformulée lors de la mise à jour : l'intégration continue recalcule les métriques à partir des exécutions stockées, alors que chaque mesure présentée vient d'exécutions réelles.
- Confirmé après le spike du 2026-11-16 : le fournisseur, le point d'accès, le modèle et la clé sont lus dans l'environnement.
