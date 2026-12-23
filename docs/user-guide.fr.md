# Guide de l'utilisateur

Comment un ingénieur utilise le chat web du copilote (étape H8 du plan, exigence FR-UI-01) : le démarrer, poser une question sur le fil numérique de la pompe à perfusion GPCA, lire la réponse et confirmer un cas de test rédigé.

## Démarrer le chat web

Avec Docker, depuis la racine du dépôt (voir le [guide d'exploitation](operations.md)) :

```bash
docker compose up --build --wait
```

Sans Docker, dans l'environnement de développement du dépôt (`python scripts/dev.py install` fait) :

```bash
dtc serve
```

Sous Windows, si une politique de contrôle des applications bloque un module compilé du chat (message `DLL load failed while importing cygrpc`), démarrez-le avec Docker comme ci-dessus.

Ouvrez ensuite <http://localhost:8000/>. `dtc serve --port 8080` écoute sur un autre port. <span class="v3">Le chat n'a pas de connexion par mot de passe : les deux commandes ne répondent que sur l'ordinateur qui les lance. `--host 0.0.0.0` l'ouvrirait à tous les appareils du réseau : ne l'utilisez que sur un réseau de confiance.</span>

Par défaut, le copilote tourne en mode replay : il sert les réponses enregistrées à partir d'un modèle réel, réexécute leurs appels d'outils sur le graphe actuel, et n'a besoin ni d'identifiant ni de réseau. Un modèle réel se choisit avec les variables d'environnement `DTC_*` (tableau dans `src/digital_thread_copilot/llm/__init__.py`, [ADR-0010](adr/0010-llm-access-and-replay-mode.md)).

## Poser une question

Sur un chat vide, les questions du scénario de démonstration sont proposées ; cliquez sur l'une d'elles ou tapez une question. Trois types de questions sont attendus :

| Type | Exemple |
| --- | --- |
| Traçabilité | Component GPCA-ME09: which requirements is it responsible for? |
| Impact | If component GPCA-ME04 changes, which test cases are affected? |
| Couverture | Is requirement GPCA-R12 verified by any test case? |

En mode replay, seules les questions enregistrées ont une réponse ; une autre question reçoit un message qui le dit et renvoie aux questions proposées. Quand le copilote ne peut pas répondre pour une autre raison (par exemple un modèle réel qui ne répond pas), le chat le dit en une ligne ; les détails sont dans le journal du serveur.

## Demander une architecture ou un rapport de traçabilité

L'ingénieur choisit le mode de chaque message. Un message qui commence par `/architecture` reçoit une réponse des outils de génération du copilote (étape H5 du plan, décision H5-T) ; `/draft` suivi d'une exigence rédige un cas de test sans modèle (section [Rédiger un cas de test et le confirmer](#rediger-un-cas-de-test-et-le-confirmer)) ; tout autre message est une question sur le graphe, comme ci-dessus.

| Message | Exemple | Ce que fait le copilote |
| --- | --- | --- |
| `/architecture` et une demande d'architecture | `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.` (aussi proposée sur un chat vide) | Lit les exigences avec ses outils, propose les parts qui les satisfont, et vérifie l'extrait SysML v2 avant de le montrer : il s'analyse avec 0 erreur par l'analyseur du modèle, chaque exigence existe et est satisfaite par au moins une part, aucun nom n'est déjà utilisé dans le modèle. Les nouvelles parts prennent le prochain identifiant d'élément du modèle (`GPCA-ME19`, `GPCA-ME20`, ...). |
| `/architecture` et une demande de rapport | `/architecture Write the traceability report of GPCA-R01, GPCA-R03 and GPCA-R05.` | Liste, pour chaque exigence, les éléments du modèle qui la satisfont, les cas de test qui la vérifient et leur dernier résultat enregistré, sous forme de tableau Markdown. Rien à confirmer. |

Une proposition d'architecture est montrée comme un extrait SysML v2 avec Confirm et Cancel, comme un cas de test rédigé : rien n'est écrit tant que l'ingénieur ne l'a pas confirmée. Une fois confirmée, elle est ajoutée à la fin du paquet du modèle de la copie de travail (`model/gpca.sysml`, jamais `data/gpca`) : une définition de part et une part par composant proposé, et un `satisfy` par exigence et composant ; la copie est ingérée à nouveau, donc les réponses suivantes voient les nouvelles parts et leurs liens, et une seconde proposition prend les identifiants suivants.

En mode replay, seule la demande enregistrée a une réponse : `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.`, enregistrée avec GitHub Copilot `auto` (le modèle qui l'a servie est nommé dans l'enregistrement), et non avec le modèle des autres questions enregistrées. Une autre demande a besoin d'un modèle réel.

Limite : avec qwen3:8b servi par Ollama, la demande d'architecture n'aboutit pas (3 essais le 2026-12-06) : le modèle lit les exigences, puis le tour se termine sans proposition et le copilote donne la réponse fixe. On ne sait pas si l'appel de `propose_architecture` n'a pas été décodé ou si le modèle a abandonné, car le copilote remplace une réponse vide par la réponse fixe. Utilisez pour cette demande un modèle d'un abonnement GitHub Copilot ou d'un autre fournisseur.

## Relire une modification { .v3 }

`/review` suivi des artefacts modifiés, par exemple `/review GPCA-ME03 GPCA-R01`, liste pour chacun les éléments du modèle, les exigences et les cas de test qu'il touche, puis les cas de test à relancer et les exigences qui restent sans test. `/review` seul compare la copie de travail au cas d'étude et relit ce qui diffère. La commande n'écrit rien.
{ .v3 }

Aucune relecture n'est enregistrée, cette commande a donc besoin d'un modèle réel : en mode replay, le chat dit qu'il n'a pas de réponse. `/review` seul liste quand même les modifications trouvées.
{ .v3 }

## Lire la réponse

1. Les étapes de l'agent : une étape repliée par outil appelé sur le graphe. Son titre dit ce qui a été demandé à l'outil et ce qu'il a trouvé (par exemple `trace GPCA-ME09: 3 linked artifacts`) ; dépliez-la pour lire ses arguments et son résultat complet. Un appel refusé est montré comme une erreur.
2. La réponse. Chaque identifiant qu'elle contient est un lien vers sa section de la page [Artefacts du cas d'étude](case-study.md) de ce site (exigences `GPCA-R..`, éléments du modèle `GPCA-ME..`, cas de test `GPCA-T..`, résultats `GPCA-T..-RES`), qui liste son texte et ses liens.
3. **Trace** : les liens que les outils ont renvoyés pour cette réponse, écrits comme des chaînes de l'élément du modèle à l'exigence, au cas de test, au résultat, par exemple `GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (passed)`. Un lien n'est écrit que si un outil l'a renvoyé ; pour une question d'impact, l'outil renvoie les artefacts touchés sans le chemin, donc la chaîne dit `-affects->`.
4. **Cited artifacts** : les identifiants sur lesquels repose la réponse, eux aussi avec un lien.
5. **Image du sous-graphe** (étape H9 du plan) : les mêmes artefacts et liens, dessinés avec une colonne par type (élément du modèle, exigence, cas de test, résultat de test, chacun avec sa forme et sa couleur). Les artefacts sur lesquels les outils ont été interrogés ont une bordure plus épaisse ; un résultat de test montre son statut, calculé quand l'outil a exécuté le cas de test ; les liens d'une question d'impact sont en pointillés, puisque l'outil ne donne pas de chemin.
6. Quand le garde-fou a rejeté une réponse du modèle (un identifiant qu'aucun outil n'a renvoyé, ou aucun identifiant), une dernière ligne en italique dit si le modèle a été interrogé une fois de plus ou si la réponse a été remplacée par la réponse fixe « No supporting artifact found. » ([ADR-0016](adr/0016-guardrail-against-ungrounded-identifiers.md)). La trace est écrite à partir de la réponse acceptée seulement, et pas du tout après la réponse fixe.

Réponse à S1 (traçabilité, outil `trace`) : la trace, les artefacts cités et l'image du sous-graphe.

![Chat web : trace et image du sous-graphe pour GPCA-ME09](images/web-chat-subgraph-trace.png)

Réponse à S3 (résultat calculé par l'outil `test_results`, qui exécute le cas de test sur le modèle de référence de la pompe) : exigence, cas de test et son résultat.

![Chat web : trace et image du sous-graphe pour GPCA-R05](images/web-chat-subgraph-results.png)

Réponse à S2 (impact, outil `impact`) : les artefacts touchés, reliés à celui qui change par des liens en pointillés ; les liens qui sautent une colonne passent au-dessus des artefacts.

![Chat web : image du sous-graphe d'une question d'impact sur GPCA-ME04](images/web-chat-subgraph-impact.png)

## Rédiger un cas de test et le confirmer

Le chat n'écrit jamais dans les fichiers du dépôt. Au démarrage, `dtc serve` copie le cas d'étude (`data/gpca`) dans une copie de travail, `gpca` dans le dossier d'application du chat (`DTC_UI_ROOT`, par défaut un dossier du répertoire temporaire du système), et sert le graphe de cette copie ; une copie laissée par un démarrage précédent est remplacée, donc chaque démarrage part des fichiers du dépôt.

1. Tapez `/draft` suivi d'une exigence, par exemple `/draft GPCA-R12` (aussi proposé sur un chat vide). Le copilote rédige un cas de test avec l'outil `draft_test_case` (étape H4 du plan), vérifié avec le schéma du fichier des cas de test ; aucun modèle n'est nécessaire, donc cela fonctionne en mode replay. Une exigence qui a déjà un cas de test, ou dont le texte ne permet pas de donner les étapes, reçoit une ligne qui dit pourquoi, et rien n'est proposé.
2. Le chat montre le brouillon tel qu'il sera écrit (identifiant, titre, l'exigence qu'il vérifie, given, when, then), puis demande avec deux boutons, **Confirm** et **Cancel** (exigence FR-GRD-02).
3. **Cancel**, ou pas de réponse dans les 10 minutes : rien n'est écrit. **Confirm** : le brouillon est ajouté au fichier des cas de test de la copie de travail, l'écriture est journalisée, la copie est ingérée à nouveau et l'agent est reconstruit sur le nouveau graphe. Le premier brouillon est `GPCA-T13`, le suivant `GPCA-T14`.
4. Les outils des questions suivantes voient le nouveau cas de test : après avoir confirmé le brouillon pour GPCA-R12, demandez « Is requirement GPCA-R12 verified by any test case? » et dépliez l'étape `test_results GPCA-R12` : elle liste `GPCA-T13`.

Les deux mêmes boutons apparaissent sous une réponse quand l'agent propose lui-même une écriture (par exemple une proposition d'architecture, étape H5 du plan) : chaque proposition passe par la même confirmation.

Limite connue en mode replay : le texte de la réponse est celui qui a été enregistré et ne change pas avec le graphe. Les étapes des outils et la trace lisent le nouveau graphe, le texte de la réponse non ; la réponse suivante ne montre le nouveau cas de test dans son texte qu'avec un modèle réel (par exemple `qwen3:8b` sur Ollama, voir les variables `DTC_*`).

## Limites de cette version

- Une question à la fois : le chat ne garde pas le contexte des questions précédentes.
- La copie de travail est partagée par tous les chats ouverts sur le même serveur, et elle est perdue quand le serveur redémarre (elle est recopiée depuis `data/gpca`).
- On ne peut pas joindre de fichier à une question : le copilote répond à partir du graphe du cas d'étude seulement.
- Les liens des identifiants pointent vers le site publié : ils ont besoin d'une connexion réseau, même quand le chat tourne en mode replay.
