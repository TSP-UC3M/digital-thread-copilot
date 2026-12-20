# Protocole d'évaluation

!!! warning "Brouillon, à geler avant toute mesure"
    Ce protocole est un brouillon. Il est gelé par un tag avant la première exécution de l'évaluation ; après le gel, toute modification est un écart daté enregistré sur cette page. Les points marqués « À décider » sont ouverts. Aucune mesure n'a été faite.

## 1. Objet

Trancher l'hypothèse du projet : les réponses d'un copilote LLM limité à des outils déterministes sur un graphe de connaissances des artefacts citent les bons artefacts avec un rappel et une précision d'au moins 0,90 et un taux d'hallucination d'au plus 5 %, et avec un rappel significativement plus élevé que le même LLM à qui l'on donne tous les artefacts sous forme de texte dans son contexte, sans graphe ni outils. Observation secondaire, indicative : des ingénieurs qui utilisent le copilote répondent plus vite que par une recherche manuelle.

L'hypothèse a deux critères (registre de décision ADR-0001) :

- Critère principal, automatisé. Le copilote atteint des seuils absolus et a un rappel significativement plus élevé que le même modèle à qui l'on donne tous les artefacts dans son contexte (configuration R2 de la section 3).
- Critère secondaire, indicatif. Le temps et la justesse face à une recherche manuelle par des participants extérieurs au groupe.

## 2. Matériel

| Élément | Définition | Gelé par |
| --- | --- | --- |
| Cas d'étude | Fil numérique de la pompe à perfusion GPCA : 12 exigences, le modèle SysML v2, 12 cas de test, leurs liens | Tag sur les données, avant l'écriture des questions |
| Liens de référence | Chaque lien satisfies, verifies et depends-on, relu par un membre qui n'en est pas l'auteur | Même tag |
| Questions | 20 questions : au moins 6 de traçabilité, 6 d'impact, 6 de couverture | Tag avant toute exécution du copilote |
| Réponses de référence | Pour chaque question, l'ensemble des identifiants requis et l'ensemble des identifiants acceptables | Même tag que les questions |

Règles pour les questions :

1. Chaque question a pour réponse un ensemble d'identifiants d'artefacts. Un identifiant requis doit être cité ; un identifiant acceptable peut être cité sans pénalité (par exemple un élément intermédiaire du modèle sur le chemin) ; tout autre identifiant est une erreur.
2. Les réponses de référence sont dérivées des liens de référence par un script quand c'est possible, et vérifiées par un membre qui n'a pas écrit la question.
3. Les questions sont écrites avant que leur auteur ait vu une réponse du copilote, et ne sont jamais modifiées après le gel. Une question reconnue fausse après le gel est signalée et exclue de toutes les configurations, avec la raison.
4. Un script confirme que chaque identifiant des réponses de référence existe dans le graphe.

## 3. Configurations

Les trois utilisent le même modèle, la même version, le même fournisseur, le même réglage du raisonnement et la même version du SDK.

| Configuration | Entrée donnée au modèle | Outils | Rôle |
| --- | --- | --- | --- |
| C : copilote | Question | Nos outils seulement | Système évalué |
| R1 : question seule | Question | Aucun | Borne basse, présentée |
| R2 : artefacts dans le contexte | La question et le texte de tous les artefacts du cas d'étude | Aucun | Référence du critère principal |

- Modèle : `qwen3-8b-ctx24k`, créé à partir de `eval/Modelfile` : `qwen3:8b` (digest `500a1f067a9f`) avec une longueur de contexte de 24576 tokens (digest `ce6b07d5de53`), servi par Ollama sur l'ordinateur de Ferdinand Lacroix par son point d'accès compatible OpenAI (`http://localhost:11434/v1`) et l'API `responses` du SDK (`DTC_WIRE_API=responses`), effort de raisonnement `none`, GitHub Copilot SDK 1.0.34 (registre de décision ADR-0015, décisions de Ferdinand Lacroix, 2026-12-03). La même longueur de contexte vaut pour C, R1 et R2, donc aucun prompt n'est tronqué. L'API est `responses` parce que, par l'API `completions`, le SDK ne transmet pas le réglage du raisonnement à Ollama : Qwen3 raisonne alors à chaque appel (exécutions de vérification du harnais, 2026-12-03 : 900 à 1 900 caractères de raisonnement par exécution avec `none` ; Ollama appelé directement respecte `none` ; le commutateur `/no_think` de Qwen3, dans la question ou dans le message système, ne le désactive pas). Par `responses`, les exécutions de vérification ne montrent aucun raisonnement. Écart par rapport aux enregistrements de l'étape H2 du plan, qui utilisaient l'API `completions` avec le raisonnement actif ; la démonstration les rejoue et n'est jamais mesurée. La version d'Ollama et la longueur de contexte du modèle chargé sont enregistrées dans chaque fichier d'exécution. Une réplication optionnelle avec un modèle de l'abonnement GitHub Copilot d'un membre est présentée à part et ne tranche pas l'hypothèse. Avec l'abonnement Copilot Free ou Student, le SDK n'offre que le modèle `auto`, choisi par Copilot (2026-12-05) : les modèles qui ont servi chaque exécution sont alors enregistrés à partir du SDK (`served_models`), le fichier d'exécution est `eval/runs/replication-copilot-auto.json` avec le but `replication`, et le quota du compte est vérifié après les 20 premières exécutions (`--limit 20`) avant que la même commande reprenne ; si 20 exécutions utilisent plus de 5 % du quota mensuel, la réplication s'arrête et est présentée comme partielle (décision I2-REP de Ferdinand Lacroix, 2026-12-05).
- Répétitions : chaque question est exécutée 3 fois dans chaque configuration, dans des sessions séparées : 20 x 3 x 3 = 180 exécutions.
- Le SDK n'expose ni température ni graine. La variabilité d'une exécution à l'autre est donc mesurée par les répétitions et présentée ; elle n'est pas contrôlée.
- Chaque mesure vient d'une exécution réelle. Les réponses rejouées servent aux tests et à la démonstration seulement et ne sont jamais mesurées.
- Ordre : les 180 exécutions sont faites dans un ordre tiré au hasard avec une graine enregistrée, pour qu'une dérive du fournisseur ne favorise pas une configuration.

## 4. Métriques

Pour une exécution, soit C l'ensemble des identifiants cités dans la réponse, Q les identifiants requis, A les identifiants acceptables et G les identifiants qui existent dans le graphe.

| Métrique | Définition | Convention |
| --- | --- | --- |
| Rappel | \|C ∩ Q\| / \|Q\| | Chaque question a au moins un identifiant requis |
| Précision | \|C ∩ (Q ∪ A)\| / \|C\| | 0 quand C est vide et que Q ne l'est pas |
| Taux d'hallucination | \|C \ G\| / \|C\|, part des identifiants cités qui n'existent pas | 0 quand C est vide ; présenté par exécution et cumulé sur tous les identifiants cités |
| Temps | Secondes entre la question et la réponse complète donnée à l'utilisateur | Pour C, le nouvel essai du garde-fou est inclus ; présenté, sans seuil dans le critère principal |

- Les identifiants sont extraits de la réponse par un motif fixe défini avec le schéma d'identifiants du cas d'étude ; l'extraction est testée unitairement sur des exemples écrits à la main.
- La précision et le taux d'hallucination sont calculés deux fois pour le copilote : sur la réponse brute de l'agent, et sur la réponse renvoyée à l'utilisateur après le garde-fou. Sinon la métrique mesurerait le garde-fou et non l'approche. Une réponse remplacée par la réponse fixe « aucun artefact à l'appui » a un C vide.
- Un identifiant écrit dans le texte de la question est neutre : sauf s'il est un identifiant requis, il est retiré de C avant chaque métrique, donc il ne compte ni comme une erreur ni comme un identifiant correct. Raison : une réponse correcte répète le sujet de la question, qui n'est pas un identifiant acceptable de la plupart des questions (décision de Ferdinand Lacroix, 2026-12-03, avant toute exécution mesurée).
- Analyse de sensibilité, prévue avant toute exécution mesurée : la précision est recalculée en comptant un résultat de test `GPCA-Tnn-RES` comme acceptable quand son cas de test `GPCA-Tnn` est requis ou acceptable pour la question (un témoin de la réponse). Elle est appliquée aux trois configurations et présentée à côté du critère principal ; elle ne le remplace jamais, et les seuils se lisent avec la règle ci-dessus. Raison : les outils du copilote renvoient le résultat d'un cas de test avec lui, et l'exécution de vérification de C sur Q01 a cité GPCA-T01-RES (décision de Ferdinand Lacroix, 2026-12-04). Calculée à l'étape I4 du plan à partir des identifiants cités stockés pour chaque exécution.
- Par question et par configuration, chaque métrique est la moyenne des 3 répétitions. Cela donne 20 valeurs par configuration ; la question est l'unité d'analyse.

## 5. Critère principal

Métrique principale : le rappel, seule métrique testée pour la comparaison (décision de Ferdinand Lacroix, 2026-11-22). La comparaison du critère principal est C contre R2 sur le rappel.

Le critère principal est rempli quand toutes les conditions suivantes sont vraies :

1. Le rappel moyen de C sur les 20 questions est d'au moins 0,90.
2. La précision moyenne de C, sur la réponse brute de l'agent, est d'au moins 0,90.
3. Le taux d'hallucination cumulé de C, sur la réponse brute de l'agent, est d'au plus 5 %.
4. Le rappel de C est plus élevé que celui de R2, et la différence est significative au niveau 0,05 dans le test apparié de la section 6.

Verdict : « accepted » quand 1 à 4 sont vraies ; « rejected » quand 4 échoue ou quand le rappel est sous son seuil ; « partially supported » dans les autres cas, avec la liste de ce qui tient et de ce qui ne tient pas. Le verdict est donné par seuil, avec la valeur mesurée.

Les seuils 2 et 3 se lisent sur la réponse brute de l'agent, avant le garde-fou ; la précision et le taux d'hallucination après le garde-fou sont présentés à côté (décision de Ferdinand Lacroix, 2026-11-22). Raison : le garde-fou retire les identifiants qui n'existent pas dans le graphe, donc un seuil lu après lui mesurerait le garde-fou et non l'approche.

## 6. Analyse statistique

Analyse par le membre chargé des statistiques (Elio Bonnenfant), écrite sous forme de script avant les exécutions et lancée sur les fichiers de résultats gelés.

- Unité : la question. Valeurs appariées : le rappel moyen de C et de R2 pour chacune des 20 questions.
- Test : test des rangs signés de Wilcoxon sur les 20 différences, bilatéral, niveau 0,05, p-value exacte. Raison : les valeurs sont des proportions bornées avec beaucoup d'ex aequo à 1 et aucune raison de supposer une distribution normale, et le plan est apparié. Les questions dont la différence est nulle sont écartées par le test ; leur nombre est présenté. Analyse de sensibilité : un test de permutation par inversion de signe sur la différence moyenne, avec les mêmes données ; les deux p-values sont présentées, et le résultat de Wilcoxon tranche.
- Taille d'effet : corrélation rang-bisériale pour paires appariées, et médiane des différences avec un intervalle bootstrap à 95 % (10 000 rééchantillonnages des questions, graine enregistrée).
- Plusieurs métriques et comparaisons : seul le test de la métrique principale tranche le critère. Les autres comparaisons (précision et taux d'hallucination de C contre R2 ; les trois métriques de C contre R1) sont secondaires : elles sont présentées avec des p-values ajustées par la procédure de Holm et décrites comme exploratoires.
- Variabilité : pour chaque configuration, l'étendue des 3 répétitions par question et le nombre de questions dont les 3 réponses diffèrent.

Puissance, calculée avant toute mesure. Avec 20 questions appariées et un niveau bilatéral de 0,05, une puissance de 0,80 demande une différence moyenne standardisée d'environ 0,66 pour un test t apparié (loi de Student non centrée) et d'environ 0,68 pour le test de Wilcoxon (simulation avec des différences normales, 4 000 réplications : puissance 0,78 à 0,66 et 0,83 à 0,70). Seuls de grands effets peuvent être détectés. De plus, le test exact ne peut pas atteindre 0,05 si moins de 6 questions ont une différence non nulle, toutes dans le même sens. Si le copilote et R2 répondent tous les deux parfaitement à la plupart des questions, le test ne sera pas significatif quelle que soit la qualité du copilote : un résultat non significatif est alors présenté comme non concluant, et non comme la preuve d'une absence de différence.

## 7. Critère secondaire : référence manuelle

Indicatif seulement ; le verdict sur l'hypothèse n'en dépend pas.

- 3 participants extérieurs au groupe, chacun répondant à 10 questions : 5 par recherche manuelle dans les artefacts et 5 avec le copilote, dans un ordre croisé (les questions et l'ordre sont équilibrés entre participants).
- Mesuré : le temps par question et la justesse par rapport aux réponses de référence. Présenté : par participant et par condition, sans test de significativité.
- Seuil de l'énoncé du problème, lu comme indicatif : temps réduit d'au moins 50 % avec le copilote.
- À écrire avant la première session (étape I3 du plan) : profil demandé aux participants, texte de présentation, consentement à l'usage anonyme des temps, ce qui est enregistré. Les données brutes sont stockées sans les noms.
- Si moins de 3 participants sont confirmés le 2026-11-27, la référence n'est pas faite et le critère secondaire est présenté comme non mesuré.

## 8. Menaces à la validité

Classées d'après Wohlin et al. (conclusion, interne, construit, externe).

| Type | Menace | Traitement |
| --- | --- | --- |
| Conclusion | 20 questions donnent une faible puissance ; les effets plafond la réduisent encore | Puissance indiquée à la section 6 ; taille d'effet et intervalle présentés ; un résultat non significatif est dit non concluant |
| Conclusion | Plusieurs métriques et comparaisons | Une seule métrique principale ; ajustement de Holm pour les autres |
| Conclusion | Les réponses varient d'une exécution à l'autre et les réglages de génération ne peuvent pas être fixés | 3 répétitions par question ; variabilité présentée |
| Interne | Les questions et les réponses de référence sont écrites par l'équipe qui construit le copilote | Gelées avant toute exécution ; relues par un non-auteur ; dérivées des liens de référence par script quand c'est possible |
| Interne | Les outils peuvent être ajustés sur les questions de l'évaluation | Les questions de fumée utilisées en développement sont distinctes des 20 questions de l'évaluation |
| Interne | Formulation d'une question (Q09) proposée par un assistant d'IA et acceptée par l'auteur ; anglais des autres corrigé par l'assistant : biais possible vers des tournures de phrases d'un LLM | Chaque question conçue et validée par les membres |
| Interne | Dérive du fournisseur pendant les exécutions | Ordre aléatoire des exécutions avec une graine enregistrée ; dates enregistrées |
| Construit | Citer les bons identifiants n'est pas la même chose qu'une réponse utile | Indiqué comme limite ; la référence manuelle donne un second regard, indicatif |
| Construit | Le garde-fou change la précision et le taux d'hallucination | Seuils lus sur la réponse brute ; valeurs après le garde-fou présentées |
| Construit | Le petit cas d'étude tient entièrement dans le contexte de R2, donc la différence avec le copilote peut être petite | Indiqué ; l'argument du passage à l'échelle relève de la discussion, pas du critère |
| Externe | Un seul petit cas d'étude, écrit en partie par l'équipe (modèle, modèle de référence pour les tests) | Indiqué ; aucune affirmation au-delà de ce cas |
| Externe | Un seul modèle et un seul fournisseur : un petit modèle local, dont l'appel d'outils est plus faible que celui des grands modèles hébergés | Un seuil manqué est discuté comme une limite possible du modèle ; une réplication avec un autre modèle est présentée à part si l'équipe la fait ; sinon indiqué comme limite |
| Externe | 3 participants dans la référence manuelle | Indicatif seulement |

## 9. Données et reproductibilité

- Chaque exécution est stockée sous `eval/` avec : identifiant de la question, configuration, répétition, réponse brute, réponse après le garde-fou, appels d'outils, tokens, durée, modèle et version, version du SDK, date et commit du code. Une commande les lance et écrit le fichier d'exécution lu par l'analyse : `python eval/run.py --out eval/runs/measurement.json` (étape I2 du plan) ; relancée, elle reprend.
- Chaque tour du modèle attend au plus 1200 s ; ce délai est fixe et enregistré dans le fichier d'exécution (les exécutions de vérification du harnais ont pris jusqu'à 535 s pour R2 sur l'ordinateur des exécutions).
- Seule une défaillance de l'infrastructure (connexion, délai dépassé, erreur du serveur Ollama ou du SDK) est relancée, une fois, et listée comme un écart ; une seconde défaillance arrête la commande, qui est ensuite reprise. Une réponse fausse ou vide du modèle n'est jamais relancée : c'est un échec mesuré. Le fichier est écrit après chaque exécution complète seulement, donc une reprise saute les exécutions stockées par leur identifiant (question, configuration, répétition) et relance une exécution qui a été interrompue (décision de Ferdinand Lacroix, 2026-12-03).
- Une commande recalcule chaque tableau de la page des résultats à partir de ces fichiers ; un test unitaire vérifie chaque métrique sur un exemple calculé à la main.
- Le gel de ce protocole, des données et des questions est un tag ; la page des résultats cite le tag et liste chaque écart.
- Note ajoutée le 2026-12-04, après le gel (tag `eval-protocol-v1`), sans aucun changement de méthode : Ollama garde le prompt qu'il vient de traiter et réutilise son début commun dans la requête suivante, donc une exécution est plus rapide quand celle d'avant partage ce début (les artefacts de R2, environ 7 500 tokens : 462 s pour la première R2 de la nuit, 89 s en moyenne). Le temps d'une exécution dépend donc de l'ordre des exécutions ; les temps sont présentés, jamais testés.

## 10. Références méthodologiques

Vérifiées selon la règle R1 par Ferdinand Lacroix le 2026-11-22 sur les pages de l'éditeur ou de JSTOR, sauf indication contraire. Entrées dans `docs/references.bib`.

| Usage | Référence | Identifiant |
| --- | --- | --- |
| Test apparié | F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bulletin*, vol. 1, no. 6, pp. 80-83, 1945 | doi:10.2307/3001968 |
| Comparaisons multiples | S. Holm, "A simple sequentially rejective multiple test procedure," *Scandinavian Journal of Statistics*, vol. 6, no. 2, pp. 65-70, 1979 | JSTOR 4615733 |
| Taille d'effet | D. S. Kerby, "The simple difference formula: an approach to teaching nonparametric correlation," *Comprehensive Psychology*, vol. 3, article 1, 2014 | doi:10.2466/11.IT.3.1 |
| Plan d'expérience et menaces | C. Wohlin et al., *Experimentation in Software Engineering*, Springer, 2012 (1re édition ; une 2e édition existe, 2024) | doi:10.1007/978-3-642-29044-2 |
| Méthode d'étude de cas | P. Runeson and M. Höst, "Guidelines for conducting and reporting case study research in software engineering," *Empirical Software Engineering*, vol. 14, no. 2, pp. 131-164, 2009 | doi:10.1007/s10664-008-9102-8 |
| Puissance | J. Cohen, *Statistical Power Analysis for the Behavioral Sciences*, 2nd ed., Lawrence Erlbaum Associates, 1988 | ISBN 0-8058-0283-5 |
