---
status: v3
---

# Protocole d'évaluation de la version 3

Question : pour quelle taille de modèle et de fil numérique un copilote sur un graphe vaut-il la peine, et à quel coût ?
Tout ce que cette page ne change pas est le [protocole de la version 1](../evaluation-protocol.md) : métriques,
configurations, ordre aléatoire, une nouvelle session par exécution. Le verdict suit
[l'ADR-0020](../adr/0020-verdict-two-models-two-sizes.md). Aucune exécution mesurée de la version 3 n'existait quand
cette page a été gelée.

## 1. Hypothèses

Elles sont confrontées aux résultats, quels qu'ils soient.

- **Taille du fil** : sur un petit fil, C n'est pas moins bon que R2 ; sur un grand, dont le texte est plus long que ce
  que le modèle accepte, C est meilleur que R2.
- **Taille du modèle** : l'écart entre C et R2 est plus grand avec le petit modèle local qu'avec Copilot auto.
- **Coût** : C lit moins de tokens d'entrée par question que R2, et l'écart grandit avec le fil.

## 2. Fils numériques et questions

| Rôle | Cas d'étude | Exigences | Questions |
| --- | --- | --- | --- |
| Petit | `data/gpca-xl`, pompe à perfusion | 60 | `eval/questions-v3-gpca.yaml`, G01 à G40 |
| Petit | `data/car`, feux extérieurs d'une voiture (ABZ 2020) | 52 | `eval/questions-v3-car.yaml`, V01 à V40 |
| Moyen | `data/plant-240`, généré | 240 | `eval/questions-v3-plant-240.yaml`, M01 à M40 |
| Grand | `data/plant-1008`, généré | 1 008 | `eval/questions-v3-plant.yaml`, L01 à L40 |

- Les questions ont été écrites par un assistant d'IA à partir des liens de référence seulement, sans lire l'agent, ses
  outils ni une exécution. L'auteur savait que l'agent avait été corrigé à partir de la question H09.
- Les réponses de référence sont dérivées par script, puis recalculées par un test unitaire.
- Ferdinand Lacroix les a relues avant le gel : chaque question des deux petits cas d'étude ; pour les fils générés, les
  40 modèles de question et six exemples détaillés. Il a aussi relu les 52 textes d'exigences de la voiture et
  39 de ses 287 liens de référence : les plus discutables et les plus utilisés par les réponses. Les autres n'ont pas été
  relus.
- La question n de M et celle de L ont le même modèle. Huit modèles (08, 09, 10, 26, 33, 34, 38, 39) filtrent tout le
  fil, donc leur réponse peut grandir avec lui : la comparaison entre 240 et 1 008 exigences est donnée avec et sans eux.
- Les questions sur la pompe ont d'autres modèles, et aucune exigence de l'installation ne dépend d'une autre : 60 et
  1 008 exigences sont comparées comme deux ensembles de questions, pas question par question.
- Q01 à Q20, H01 à H10, X01 à X20 et les dix questions de `eval/questions-dev-plant.yaml` sont des questions de
  développement dans la version 3 : jamais dans un résultat.

## 3. Modèles et configurations

| Élément | `qwen3:8b` | Copilot auto |
| --- | --- | --- |
| Accès | Local, Ollama, contexte de 24 576 tokens | GitHub Copilot, offre gratuite, modèle `auto` |
| Enregistré à chaque exécution | Empreinte, paramètres, contexte, tokens | Modèles qui ont répondu, tokens |
| Répétitions de C, R1, R2 sur les petits fils | 3, 3, 3 | 5, 3, 5 |
| Répétitions de C, R1, R2 sur le grand fil | 3, 3, 3 | 2, 2, 2 |
| Répétitions de C, R1, R2 sur le fil moyen | 1, 1, 1 | 2, 2, 2 |
| Texte donné à R2 | Coupé au contexte, comme dans la version 2 | Entier sur les petits fils et le moyen ; sur le grand, coupé à environ 1 040 000 caractères sur 1 151 163 (90 %, `--r2-context 349000`) |

Copilot refuse un message système de plus de 1 048 576 caractères, et le grand fil entier est plus long. La coupe garde
le plus grand texte accepté pendant les exécutions de contrôle du 2026-12-22 (287 225 tokens d'entrée). Avec Copilot, le
grand fil a moins de répétitions parce qu'une exécution de R2 coûte environ 2 des 200 crédits mensuels de l'offre
gratuite. Le fil moyen, hors verdict, en a moins pour économiser du temps de calcul. L'unité d'analyse est la question,
et le nombre de questions est le même partout.

C est le copilote, R1 le modèle seul, R2 le modèle avec autant du texte du fil que possible. La part du texte gardée est
enregistrée à chaque exécution.

L'agent de la version 3 diffère de celui de la version 2 par deux contrôles sur ses appels d'outils, et par rien dans son
prompt ni dans ses outils :

- un appel qui nomme un identifiant absent de la question et des résultats déjà lus est refusé ;
- un résultat de plus de 24 000 caractères est remplacé par ses comptes et la façon de restreindre l'appel.

## 4. Exécutions de développement et gel

1. Les exécutions de développement du 2026-12-22, sur des questions de développement seulement, ont testé l'agent, le
   harnais et la taille de texte que Copilot accepte. Elles ont le but `check` et n'entrent jamais dans un résultat.
2. Le nombre de répétitions est fixé avant la première exécution mesurée et ne change plus ensuite.
3. Le gel est le commit qui ajoute cette page, avec l'agent, `eval/analysis_v3.py` et le SHA-256 des quatre fichiers de
   questions, écrit dans `eval/run.py` (`V3_SHA256`). Il est marqué par le tag `eval-v3`. Ensuite, un changement de l'un
   d'eux est un écart, écrit dans la page des résultats.

Une exécution qui échoue pour une raison extérieure au modèle (serveur, réseau, quota) est refaite ; leur nombre est
donné. Une réponse fausse, vide ou refusée est un résultat et elle est gardée.

## 5. Verdict

Les cinq seuils sont ceux de l'ADR-0020, calculés par `eval/analysis_v3.py`. L'unité est la question : ses répétitions
sont d'abord moyennées.

| # | Seuil | Lu sur |
| --- | --- | --- |
| 1 | Rappel moyen de C d'au moins 0,90 | Pompe et voiture, chacune |
| 2 | Précision moyenne de C, réponse brute, d'au moins 0,90 | Pompe et voiture, chacune |
| 3 | Identifiants hallucinés de C, réponse brute, au plus 5 % | Pompe et voiture, chacune |
| 4 | Rappel de C supérieur à celui de R2, Wilcoxon, p < 0,05 après Holm sur les deux modèles | Grand fil |
| 5 | Borne basse de l'intervalle à 95 % du rappel C moins R2 au-dessus de -0,10, et moins de tokens d'entrée | Pompe et voiture ensemble |

Un modèle est accepté quand les cinq tiennent, rejeté quand le 1 ou le 4 échoue, partiellement soutenu sinon. Donnés
sans décider : le fil moyen, les tokens et les secondes par question, les résultats par type de question, les tailles
d'effet, et l'écart entre la pompe et la voiture. Cet écart est lu avec une marge de 0,10 de rappel ; « généralisation
montrée » demande que tout l'intervalle à 95 % soit au-dessus de -0,10.

## 6. Menaces à la validité

| Type | Menace | Traitement |
| --- | --- | --- |
| Interne | Les seuils 4 et 5 ont été choisis après les résultats des versions 1 et 2 | Nouvelles questions ; gelés avant toute exécution mesurée |
| Interne | Le message système et les descriptions d'outils utilisent des identifiants d'exemple de la pompe (`GPCA-...`) | Signalé ; la généralisation à la voiture est donnée |
| Interne | Questions et données écrites par un assistant d'IA | Réponses de référence par script ; relecture par Ferdinand Lacroix (section 2) |
| Construit | Sur le grand fil, R2 ne voit qu'une partie du texte, donc ses oublis peuvent venir de la coupe | La part gardée est enregistrée ; le rappel est aussi donné sur les questions dont tous les identifiants requis sont dans le texte gardé |
| Construit | Le grand fil est généré et plus régulier qu'un vrai | Jamais utilisé pour les seuils 1 à 3 et 5 ; rappelé avec le verdict |
| Construit | Les données de la voiture paraphrasent une spécification publique ; là où sa séquence de feux 7 la contredit, le modèle de référence suit la spécification, et deux courbes sont lues à l'œil | Signalé dans `data/car/PROVENANCE.md` ; cela touche seulement les résultats de test, pas les liens |
| Statistique | Avec 40 questions par cas, la comparaison entre la pompe et la voiture peut manquer un vrai écart | Hors verdict. Avec la dispersion de la version 2 (écart type de 0,20 par question), la puissance est d'environ 61 % pour une marge de 0,10 : « non montré » ne veut pas dire « moins bon » |
| Externe | Un modèle local, un service hébergé, deux petits cas d'étude | Le verdict nomme les modèles et les cas d'étude |
| Externe | Copilot auto change avec le temps et ne peut pas être répété à l'identique | Dates et modèles servis enregistrés |
