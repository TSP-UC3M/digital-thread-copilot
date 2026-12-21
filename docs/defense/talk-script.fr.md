# Texte de la présentation de la soutenance

Exposé de la soutenance du 2026-12-10, un PechaKucha de 20 diapositives de 20 secondes (6 min 40 s), environ 35 mots par diapositive ; le même texte, en anglais, est dans les notes de l'orateur des diapositives ([defense.pptx](defense.pptx)). L'exposé est prononcé en anglais ; cette page en est une traduction pour la lecture. Orateurs tels que décidés par l'équipe.

## 1. Une exigence d'une pompe à perfusion change. Que touche-t-elle ? (0:00, Ferdinand Lacroix)

Imaginez qu'une exigence d'une pompe à perfusion change. Quelles parties du modèle, quels tests, quels résultats touche-t-elle ? Aujourd'hui, un ingénieur répond en cherchant dans les documents à la main, et un lien manqué signifie un changement non testé dans un dispositif critique pour la sécurité.

## 2. Les ingénieurs ont besoin de réponses fiables (0:20, Ferdinand Lacroix)

Pour l'éviter, les ingénieurs ont besoin de quatre réponses : ce qui se trace vers quoi, ce qu'un changement impacte, ce qui n'est pas couvert par des tests, et un premier brouillon du test manquant. Le logiciel des dispositifs médicaux est réglementé, donc chaque réponse doit pointer vers de vrais artefacts.

## 3. Hypothèse : un copilote limité à des outils sur un graphe cite les bons artefacts (0:40, Ferdinand Lacroix)

Notre hypothèse : un copilote LLM qui ne peut utiliser que des outils déterministes sur un graphe de connaissances cite les bons artefacts, avec un rappel et une précision d'au moins 0,90, au plus 5 % d'hallucination, et un meilleur rappel que le même modèle lisant le fil entier.

## 4. Le fil numérique de la pompe GPCA : 50 artefacts liés (1:00, Elio Bonnenfant)

Nous avons construit le fil numérique de la pompe à perfusion GPCA, un cas d'étude public : 12 exigences, 14 éléments de modèle SysML v2, 12 cas de test, et 12 résultats calculés sur un modèle de référence. Cinquante artefacts liés.

## 5. Une ontologie donne un sens à chaque lien (1:20, Elio Bonnenfant)

Une ontologie OWL, alignée sur les vocabulaires OSLC de gestion des exigences et de la qualité, donne à chaque artefact un type et à chaque lien un sens : satisfait, vérifie, rend compte de. Des shapes SHACL vérifient tout le graphe à chaque build.

## 6. Le modèle n'atteint le graphe que par des outils (1:40, Ferdinand Lacroix)

Alors, comment cela fonctionne-t-il ? L'ingénieur parle à un chat web. Au démarrage, l'application construit le graphe RDF à partir des fichiers du dépôt. Le modèle de langage ne lit jamais le graphe : il peut seulement appeler des outils. Le même code tourne avec un modèle en direct ou un rejeu enregistré.

## 7. Huit outils déterministes, un garde-fou (2:00, Séléné Colle Conte)

Huit outils déterministes : cinq lisent le graphe, comme trace, impact et trous de couverture ; trois génèrent, comme un brouillon de cas de test ou une architecture. Et un garde-fou rejette tout identifiant qu'aucun outil n'a renvoyé.

## 8. Tout le système démarre avec une seule commande (2:20, Séléné Colle Conte)

Techniquement : le GitHub Copilot SDK pilote l'agent, un modèle qwen3 local tourne via Ollama, Chainlit sert le chat, et Docker Compose démarre tout avec une seule commande. Un mode rejeu tourne sans aucune clé.

## 9. Les exigences d'un composant (2:40, Ferdinand Lacroix)

Premier exemple de l'énoncé : de quelles exigences ce composant s'occupe-t-il ? Pour le capteur de débit GPCA-ME09, le copilote répond R03, R06 et R07, lues dans le graphe par ses outils. Chaque identifiant est un lien vers son artefact.

## 10. Les tests touchés par un changement (3:00, Ferdinand Lacroix)

Deuxième exemple : quels tests un changement touche-t-il ? Si le composant ME04 change, le copilote répond T05, T06 et T07, et montre le sous-graphe qui les relie au composant par ses exigences.

## 11. Un test rédigé, écrit seulement une fois confirmé (3:20, Ferdinand Lacroix)

Et qu'est-ce qui n'est pas couvert ? L'exigence R12 n'avait pas de test. Le copilote rédige le cas de test T13, vérifié par le schéma. Rien n'est écrit tant que l'ingénieur ne clique pas sur Confirm ; ensuite il est écrit, journalisé, et le graphe le connaît : la trace de R12 liste maintenant T13.

## 12. Une proposition d'architecture à partir des exigences (3:40, Séléné Colle Conte)

Troisième exemple de l'énoncé : proposer une architecture à partir de ces exigences. Le copilote les lit, propose trois parties qui les satisfont, et vérifie l'extrait SysML v2 avec le parseur avant de le montrer. Là encore, rien n'est écrit sans Confirm.

## 13. 20 questions figées, 3 configurations, 180 exécutions (4:00, Elio Bonnenfant)

Nous l'avons évalué avec 20 questions figées avant toute exécution, sur trois configurations : le copilote, le modèle avec la question seule, et le modèle avec le fil entier dans son prompt. Trois répétitions : 180 exécutions.

## 14. Le copilote ne cite aucun artefact qui n'existe pas (4:20, Elio Bonnenfant)

Le copilote ne cite aucun identifiant qui n'existe pas : 0 % contre 81,2 % pour le modèle seul et 1 % avec le fil entier. Rappel 0,900, précision 0,768, et environ 30 secondes par question en moyenne, contre 89 pour R2.

## 15. Hypothèse rejetée : 2 seuils sur 4 atteints (4:40, Elio Bonnenfant)

Deux seuils sont atteints, deux ne le sont pas : la précision est de 0,768, sous 0,90, et le gain en rappel sur R2 n'est pas significatif. Selon la règle fixée avant les exécutions, l'hypothèse est rejetée, et nous le rapportons tel quel.

## 16. Scrum sur GitHub : chaque changement relu (5:00, Séléné Colle Conte)

Le processus : quatre sprints d'une semaine sur GitHub, 63 issues, chaque changement par une pull request approuvée par un autre membre avec une note, sept contrôles obligatoires, une matrice de traçabilité et un journal de chaque usage de l'IA.

## 17. Q1. Les agents assistent chaque phase ; l'ingénieur décide (5:20, Séléné Colle Conte)

Les agents assisteront chaque phase, sans la remplacer : ils retrouvent, tracent et rédigent ; l'ingénieur confirme chaque écriture. Mais seulement par des outils : notre copilote n'invente aucun identifiant, contre 81,2 % sans outils.

## 18. Q2. Scrum compte là où se trouve désormais le goulot d'étranglement (5:40, Séléné Colle Conte)

Quand le code est bon marché, le goulot d'étranglement devient décider quoi construire et le vérifier. Scrum garde un backlog, des revues face aux besoins, et une deuxième approbation. L'estimation se déplace vers l'effort de revue et de vérification. L'IA a accéléré notre préparation, jamais nos fusions.

## 19. Q3. Trois éléments, chacun avec sa mesure (6:00, Elio Bonnenfant)

Trois éléments, chacun mesuré. L'ancrage : précision, rappel et taux d'hallucination. Le contrôle humain : part de la production des agents relue, et défauts après fusion. L'évaluation reproductible : questions figées et configurations de référence, jugées par des seuils et un test statistique.

## 20. Qui a fait quoi, et la suite (6:20, Séléné Colle Conte, une phrase chacun)

Ferdinand a dirigé l'équipe et le copilote, Elio les données et l'évaluation, Séléné le processus et les garde-fous. Limite : un seul petit cas d'étude. Ensuite : un fil trop grand pour le prompt, là où le graphe devrait être rentable. Merci.
