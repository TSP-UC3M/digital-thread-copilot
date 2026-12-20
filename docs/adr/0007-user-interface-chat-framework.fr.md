---
status: accepted
date: 2026-11-21
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Interface utilisateur : chat Chainlit comme adaptateur mince

## Contexte et problème

L'objectif OE4 demande une interface web ; l'énoncé présente le copilote comme l'interface du fil numérique (PROYECTO_FINAL.pdf, p. 7). La première version de ce registre, le 2026-11-15, choisissait « un framework de chat (Chainlit ou Streamlit) » et laissait le framework ouvert. Le 2026-11-19, le professeur a demandé des choix concrets et nommés ; le jury de 3 professeurs classe les projets à partir de la présentation et de sa démonstration.

## Facteurs de décision

- Un chat qui fonctionne en quelques heures, pas en quelques jours.
- Servi par la commande de démarrage unique.
- Un test scripté dans un navigateur doit être possible.
- Le jury doit voir quel outil l'agent a appelé et quels identifiants il a renvoyés (la promesse du projet est la traçabilité).
- La pile de l'agent est asynchrone (le GitHub Copilot SDK est appelé avec `await`, voir le spike du 2026-11-16).

## Options envisagées

- Chainlit, comme adaptateur mince au-dessus du paquet du copilote
- Streamlit, comme adaptateur mince au-dessus du paquet du copilote
- Front end web sur mesure
- Ligne de commande seulement

## Décision

Option retenue : « Chainlit, comme adaptateur mince au-dessus du paquet du copilote », parce que le cœur du produit est un agent conversationnel : Chainlit montre chaque appel d'outil comme une étape avec ses entrées et ses sorties, diffuse les réponses au fil de l'eau et exécute du code asynchrone nativement, alors que Streamlit réexécute tout son script à chaque message et demanderait de garder à la main la session de l'agent et la boucle d'événements. Règle de décision enregistrée avec le choix : Chainlit tant que l'agent est le cœur et que toute vue graphique ne fait qu'afficher des résultats de l'agent ; Streamlit seulement si une politique interdisait les dépendances maintenues par la communauté ou si l'application devenait d'abord un outil d'analyse de données avec un petit chat.

L'interface est un adaptateur de l'architecture hexagonale (ADR-0017, ajouté avec la page de l'architecture) : le paquet `digital_thread_copilot.ui` ne contient que les handlers Chainlit et appelle le paquet du copilote ; aucune logique d'outil, de prompt ou de garde-fou n'y vit, pour que remplacer le framework coûte peu.

### Conséquences

- Bien, parce que l'effort reste sur les outils et l'évaluation, et que les appels d'outils sont visibles dans la démonstration sans code en plus.
- Bien, parce que la version est figée et que la couche est petite : le risque de maintenance ci-dessous est borné.
- Mauvais, parce que Chainlit est maintenu par la communauté depuis mai 2025 (l'équipe d'origine s'est retirée ; les mainteneurs travaillent sous un accord de mainteneur, sans garantie de Chainlit SAS).
- Mauvais, parce que la vue du graphe et de la trace (étape H9, une extension) est moins flexible qu'avec un framework d'application de données.

### Confirmation

Un test scripté dans un navigateur pose une question et lit une réponse qui contient un identifiant d'artefact (étape H8). Un contrat import-linter en CI interdit tout import de `digital_thread_copilot.ui` depuis les autres paquets. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### Chainlit, comme adaptateur mince au-dessus du paquet du copilote

- Bien, parce que : fait pour les interfaces de chat et d'agent ; étapes d'outils, diffusion au fil de l'eau et code asynchrone natifs.
- Mauvais, parce que : maintenu par la communauté ; écosystème plus petit.

### Streamlit, comme adaptateur mince au-dessus du paquet du copilote

- Bien, parce que : activement maintenu, grande communauté, flexible pour les graphiques et les tableaux.
- Mauvais, parce que : tout le script réexécuté à chaque interaction ; étapes de l'agent et appels asynchrones à écrire à la main.

### Front end web sur mesure

- Bien, parce que : contrôle total, vue de la trace plus riche.
- Mauvais, parce que : 2 à 3 fois l'effort.

### Ligne de commande seulement

- Bien, parce que : le moins cher.
- Mauvais, parce que : faible pour le vote du jury ; contredit OE4.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T8. Décidée par Ferdinand Lacroix le 2026-11-15 (un framework de chat), puis le 2026-11-21 (Chainlit, avec la règle de décision ci-dessus), à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Versions lues le 2026-11-21 sur PyPI : chainlit 2.12.0 (août 2026, mention de maintenance par la communauté sur la page), streamlit 1.67.0 (2026-11-05). La version utilisée, chainlit 2.12.0, est figée à l'étape H8 (pull request #138).
- Exigences concernées : FR-UI-01, FR-UI-02.
