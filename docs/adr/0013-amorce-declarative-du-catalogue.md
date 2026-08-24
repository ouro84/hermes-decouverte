# L'amorce déclarative d'un catalogue

`decouverte-bilan` est livrée depuis le jalon 4 et n'a jamais tourné une seule fois. Elle refuse — c'est sa règle la plus importante — de proposer un ajustement de poids sous **huit statuts posés**, et ce plancher se compte par domaine. Relevé en SSH le 2026-08-24 :

| domaine | statuts posés | sur 8 |
|---|---|---|
| `mangas` | 1 · `rejetee` | 1 |
| `webtoons` | 2 · `rejetee`, `terminee` | 2 |
| `carriere` | 1 · `ecartee` | 1 |
| `jeux-video`, `randonnee`, `voitures` | pas encore de catalogue | 0 |

Le dispositif propose, et Arnaud arbitre depuis le tableau de bord, mais au rythme d'un statut par domaine et par semaine le plancher est à deux mois — par domaine, et sans garantie que les deux groupes soient représentés.

Le même vide coûte trois fois de plus, pour la même raison — le catalogue part vide :

- l'étape 6 du run n'écarte aucun classique déjà lu. Les requêtes en ramènent, ils notent au-dessus du seuil, ils consomment le quota. Le piège est écrit dans `decouverte-setup` depuis le jalon 4 ; il n'y avait pas de remède, seulement un avertissement ;
- l'étape 8 ne détecte aucune suite tant qu'aucune ligne ne porte un statut surveillé ;
- l'`affinite_libre` d'une famille neuve s'écrit sur des déclarations d'intention, alors que la matière la plus fiable du goût est un motif d'abandon.

## Ce qui est décidé

Un domaine peut déclarer, dans sa configuration, les candidats que son propriétaire a **déjà vus**, avec son verdict :

```yaml
amorce:
  exemples:
    - { libelle: "Death Note", verdict: terminee,   motif: "Lu d'une traite, le duel mental" }
    - { libelle: "Blame!",     verdict: abandonnee, motif: "Trop contemplatif, arrete au tome 3" }
```

`decouverte-setup` les recueille à son étape 3 bis, optionnelle. Un troisième mode du run, `mode=amorce`, déclenché à la main, retrouve chaque exemple par recherche, le **note avec les axes courants**, puis l'écrit au catalogue avec le verdict déclaré comme statut et le motif comme commentaire. Aucun envoi n'est produit.

Trois bornes tiennent la décision :

- **Les exemples ne touchent ni les axes ni les poids.** Ils alimentent `recherche.requetes` et le paragraphe `affinite_libre`. `decouverte-bilan` refuse de bouger un poids sous huit statuts, avec trois candidats par groupe et un écart d'au moins 1,0 point, parce qu'un modèle trouve une corrélation dans n'importe quel petit échantillon. Fabriquer un axe depuis deux titres déclarés serait la même faute avec moins de données.
- **Les deux signes sont exigés.** L'étape 4 du bilan compare les retenus aux écartés. Une amorce qui ne porte que des coups de cœur ne débloque rien : elle produit huit statuts posés d'un seul côté, et le tableau d'écarts reste incalculable.
- **La notation est aveugle.** Le fichier de travail du run ne porte pas le `verdict` ; il n'est relu qu'au moment d'écrire au catalogue. Sans cette séparation, le run note en sachant ce qui a plu, et le bilan « découvre » la corrélation que le run vient de fabriquer.

## L'exception au statut `proposee`

L'ADR 0004, révisé le 2026-08-20, réserve tous les statuts sauf `proposee` à Arnaud. `mode=amorce` en est la **seule exception**, et elle est bornée par construction :

- le statut vient d'un `verdict` écrit par Arnaud dans une configuration versionnée, jamais d'un jugement du modèle ;
- l'écriture reste en **ajout seul**. Aucune ligne existante n'est modifiée, y compris pour recoller un verdict à un candidat déjà proposé ;
- `retenue` n'est **jamais** écrit. En archétype `quête`, une ligne `retenue` clôt la quête : l'étape 2 bis rendrait le domaine dormant avant sa première recherche. L'amorce d'une quête n'a donc que des écartés, et ne sert qu'au dédoublonnage et aux commentaires.

L'invariant de co-édition sans verrou est préservé : deux écrivains, l'un qui ajoute en fin de fichier, l'autre qui édite des lignes existantes depuis le tableau de bord.

## Pourquoi ce n'est pas l'option écartée le 2026-08-21

Amorcer le catalogue depuis les partages `/share/Data` du NAS a été écarté, et il était demandé de ne pas le reproposer sans élément nouveau. Ce n'est pas la même chose, et l'élément nouveau est précis :

- un import en masse aurait produit des lignes **sans verdict, sans motif et sans `notes_axes`**. Or l'étape 4 du bilan ne lit **que** `notes_axes` — jamais `score`. Ces lignes n'auraient rien débloqué ;
- dix titres nommés, avec leur verdict et leur motif, notés par les axes courants, produisent exactement la matière que le bilan attend ;
- le coût est celui d'une conversation de cinq minutes, pas d'un collecteur de bibliothèque.

## Conséquences

- Un domaine coûte toujours une interview, et sa mémoire de départ tient dans la même conversation.
- Le rattrapage est possible sur les six domaines déjà en service : le bloc `amorce` s'ajoute à un YAML déployé, et la passe 1 du dédoublonnage rend le mode rejouable sans duplication.
- Deux jobs par domaine deviennent trois. Les deux jobs manuels partagent l'horaire du 29 février et le patron de `creer_variante`, qui remplace la copie de `creer_repropose`.
- Le test d'idempotence des jobs cessait d'être fiable : `"decouverte mangas" in deja` est vrai dès que `decouverte mangas repropose` existe. `job_present` compare désormais en refusant les suffixes de variante.
- `AGENTS.md`, `CLAUDE.md` et `gabarits/catalogue.tsv` portent l'exception. Une règle absolue qui souffre une exception non écrite est une règle à laquelle personne ne croira plus.
- **Une amorce vaut mieux en une seule passe.** Le bloc est cumulatif et une relance ne coûte que ses ajouts, mais la cascade de repli change le modèle sans le dire : les trois passes de `mangas` du 2026-08-24 ont noté sur `gemini-3.6-flash`, `gemini-3.5-flash` et `gemini-3.5-flash-lite`. Le catalogue n'en garde aucune trace, et le bilan compare des `notes_axes` ligne à ligne. Le seuil de 1,0 point de son étape 4 en devient la seule parade — il est désormais justifié par là autant que par la taille de l'échantillon.
- **Premier résultat, le 2026-08-24 sur `mangas` : dix-sept exemples, et aucun axe ne sépare les deux groupes de plus de 0,75 point.** `confort_de_tonalite`, qui pèse 15, sépare −0,07 — il note très légèrement mieux ce qui a été lâché. Surtout, les quatre écartés notent 71, 67, 90 et 64 : tous au-dessus du seuil de 60. La configuration ne sait rejeter aucune des œuvres qu'Arnaud a réellement rejetées. L'amorce a donc rempli son office avant même que le bilan tourne — c'est ce constat, impossible à faire sur un catalogue vide, qui justifie l'ADR.
