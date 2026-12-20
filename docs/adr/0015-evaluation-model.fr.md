---
status: accepted
date: 2026-12-03
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Modèle utilisé pour les exécutions de l'évaluation

## Contexte et problème

L'évaluation demande 180 exécutions réelles (20 questions, 3 configurations, 3 répétitions) avec un seul modèle, une seule version et un seul jeu de paramètres. Le spike a mesuré environ 3800 tokens en entrée et 80 en sortie par exécution du copilote ; le coût en tokens de 180 exécutions est très inférieur à 2 EUR pour de petits modèles payants, mais les clés payantes demandent un crédit minimal d'environ 5 USD (indiqué par Ferdinand, non vérifié).

## Facteurs de décision

- Le même modèle pour les trois configurations.
- Un lecteur doit pouvoir répéter la mesure.
- L'appel d'outils doit être assez fiable pour mesurer l'approche et non la faiblesse du modèle.

## Options envisagées

- Clé payante pour toutes les exécutions
- Modèle local pour l'évaluation principale (`qwen3:8b`, raisonnement désactivé, digest figé), clé payante seulement pour une réplication
- Copilot Free
- Clé payante pour l'évaluation principale et les sessions des participants, modèle local pour le développement, la CI et une réplication sans clé

## Décision

Option retenue : « Modèle local pour l'évaluation principale (`qwen3:8b`, raisonnement désactivé, digest figé) », décidée par Ferdinand Lacroix le 2026-12-03 (décision B-EV-D), parce qu'elle ne coûte rien, que n'importe quel lecteur peut répéter les 180 exécutions sans clé ni compte, et que c'est le modèle déjà utilisé pour les enregistrements du copilote (étape H2 du plan), donc un seul modèle tourne du développement jusqu'à la mesure. Les 180 exécutions utilisent `qwen3-8b-ctx24k`, créé à partir de `eval/Modelfile` : `qwen3:8b` (digest `500a1f067a9f`) avec une longueur de contexte de 24576 tokens (digest de la variante `ce6b07d5de53` ; les poids sont les mêmes). Il est servi par Ollama sur l'ordinateur de Ferdinand Lacroix, par le GitHub Copilot SDK avec le point d'accès d'Ollama comme fournisseur, avec l'effort de raisonnement `none` par l'API `responses` du SDK (`DTC_WIRE_API=responses`) : les exécutions de vérification du harnais ont montré que par l'API `completions` le SDK ne transmet pas le réglage du raisonnement à Ollama, donc Qwen3 raisonne à chaque appel, alors qu'Ollama appelé directement le respecte (Ferdinand Lacroix, 2026-12-03). La longueur de contexte est fixée dans le modèle parce qu'Ollama, par son point d'accès compatible OpenAI, coupe chaque prompt à sa longueur de contexte (4096 tokens par défaut) sans aucune erreur, et une requête ne peut pas la changer : les artefacts donnés à la configuration R2 font environ 9000 tokens, et la configuration C ajoute des résultats d'outils à chaque appel. 24576 plutôt que 16384 laisse de la place pour un raisonnement qui ne serait pas désactivé (Ferdinand Lacroix, 2026-12-03). C, R1 et R2 utilisent le même modèle, donc la même longueur de contexte. La quatrième option n'est pas retenue : son crédit minimal dépasse le seuil de 2 EUR du budget de l'évaluation.

Une réplication est optionnelle : après les exécutions principales, avec le compte GitHub Copilot d'un membre et un modèle inclus dans l'abonnement (pas de requête premium), seulement si le quota est vérifié avant. Elle est présentée à part, avec le nom du modèle, la date et « version non figée », et ne tranche jamais l'hypothèse.

### Conséquences

- Bien, parce que la mesure est gratuite et répétable : le digest fige les poids, la longueur de contexte est dans le dépôt (`eval/Modelfile`, un `ollama create`), et les autres réglages sont des variables d'environnement du copilote.
- Bien, parce qu'un prompt tronqué ne peut pas passer inaperçu : le harnais refuse un modèle dont la longueur de contexte n'est pas 24576, et s'arrête quand le serveur le charge avec une autre.
- Bien, parce que l'évaluation mesure les mêmes poids que les enregistrements, l'intégration continue et la démonstration.
- Mauvais, parce que les exécutions mesurées diffèrent des enregistrements de l'étape H2 du plan en trois points : le nom du modèle (`qwen3:8b` ; les deux noms et les deux digests sont enregistrés), l'API du SDK (`completions` pour les enregistrements) et le raisonnement (actif dans les enregistrements, parce que le réglage `none` était perdu sur cette API). La démonstration rejoue les enregistrements et n'est jamais mesurée.
- Mauvais, parce qu'un petit modèle local appelle les outils de façon moins fiable qu'un grand modèle hébergé : un seuil manqué peut en dire plus sur le modèle que sur l'approche. Le protocole d'évaluation cite « un seul modèle et un seul fournisseur » comme menace à la validité externe.
- Mauvais, parce que les exécutions sont lentes sur un CPU : les 180 exécutions prennent environ une nuit sur un ordinateur, donc elles ne commencent que lorsque le harnais (étape I2 du plan) et le garde-fou (étape H3 du plan) sont fusionnés.

### Confirmation

La section 3 de `docs/evaluation-protocol.md` nomme le modèle, ses digests, la longueur de contexte, le fournisseur et le réglage du raisonnement avant le gel du protocole. Chaque fichier d'exécution les enregistre (`eval/analysis.py` refuse un fichier d'exécution réel qui ne les a pas), avec la version d'Ollama et la longueur de contexte du modèle chargé ; le harnais `eval/run.py` refuse une autre longueur de contexte. Pendant les exécutions de vérification du harnais, on cherche `truncating input prompt` dans le journal du serveur Ollama.

## Avantages et inconvénients des options

### Clé payante pour toutes les exécutions

- Bien, parce que : modèle plus fort ; exécutions rapides.
- Mauvais, parce que : crédit minimal à acheter ; un lecteur a besoin d'une clé pour répéter.

### Modèle local pour l'évaluation principale (`qwen3:8b`, raisonnement désactivé, digest figé), clé payante seulement pour une réplication

- Bien, parce que : pas de clé ; répétable par n'importe qui.
- Mauvais, parce que : lent sur CPU ; appel d'outils plus faible (1 appel d'outil sauté sur 3 avec le raisonnement activé).

### Copilot Free

- Bien, parce que : aucun coût.
- Mauvais, parce que : le modèle n'est pas choisi par nous : rejetée.

### Clé payante pour l'évaluation principale et les sessions des participants, modèle local pour le développement, la CI et une réplication sans clé

- Bien, parce que : meilleures réponses là où elles sont mesurées ; réplication sans clé.
- Mauvais, parce que : crédit minimal partagé par les trois membres.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : B-EV. Soumise à l'équipe le 2026-11-16 ; décidée le 2026-12-03 (B-EV-D).
- Exigences concernées : FR-EVAL-01. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
- Analyse : notes de travail du 2026-11-16 sur le budget de l'évaluation. Le raisonnement est désactivé dans l'évaluation sauf décision contraire (décision du 2026-11-16 après le spike).
