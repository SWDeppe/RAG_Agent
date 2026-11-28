# TODO — RAG Agent

Découpage en blocs de session, dans l'ordre choisi : answer + markdown d'abord,
IO/validation/sécurité repoussés à la fin.

## Session 1 — Answer generation + chunking Markdown

- [x] Choisir la librairie pour servir `Qwen/Qwen3-0.6B` (transformers / vllm / llama.cpp)
- [x] Construire le contexte : relire le texte des chunks retrouvés par `search`
      (via leurs offsets `file_path`/`start`/`end`), l'assembler avec la question
      dans un prompt
- [x] `CLI.answer(query, k)` : search -> build context -> generate -> print/return
      une réponse texte
- [x] 2e stratégie de chunking pour `*.md` (actuellement seul `*.py` est parcouru
      dans `Index.index`, cf. `path.rglob("*.py")`)
- [x] Vérifier que les deux stratégies de chunking cohabitent proprement dans le
      même index (mêmes structures `chunk_ids` / `tfs`, juste des règles de
      découpage différentes selon l'extension)

## Session 2 — Transfert de données + validation pydantic + commandes dataset

- [ ] Définir les modèles pydantic du sujet (VI.4) : `MinimalSource`,
      `UnansweredQuestion`, `AnsweredQuestion`, `RagDataset`, `MinimalSearchResults`,
      `MinimalAnswer`, `StudentSearchResults`, `StudentSearchResultsAndAnswer`
- [ ] Persistance de l'index : écrire (`pickle` ou autre) à la fin de `index`,
      charger au début de `search`/`search_dataset`/`answer`/`answer_dataset`
      — plus jamais de ré-indexation cachée dans ces commandes
- [ ] Mapping `chunk_id -> MinimalSource` en sortie de `Searcher.search`
      (actuellement renvoie des `chunk_id` bruts)
- [ ] Fix `Searcher.search` : slice `[:k]` au lieu de `range(k)` (crash si moins
      de `k` résultats matchent)
- [ ] `CLI.search_dataset(dataset_path, k, save_directory)` : charge un
      `RagDataset`, boucle avec `tqdm` sur les questions, assemble un
      `StudentSearchResults`, écrit le JSON
- [ ] `CLI.answer_dataset(student_search_results_path, save_directory)` :
      même principe, boucle sur les `search_results` déjà calculés, produit un
      `StudentSearchResultsAndAnswer`

## Session 3 — IO/sérialisation, validation spécifique, qualité

- [ ] Réécrire `IO.py` proprement (actuellement : `Iindex` décode le *chemin*
      au lieu du *contenu* du fichier ; `Oindex` ouvre en lecture puis écrit ;
      `IO.IOError` jamais réellement levée)
- [ ] `CLI.evaluate(student_search_results_path, dataset_path)` : recall@k
      perso pour itérer sans relancer la moulinette à chaque fois
- [ ] Gestion gracieuse des cas limites partout (query vide, `k=0`, fichier
      manquant, JSON malformé) — jamais de crash non catché
- [ ] Type hints complets + docstrings (PEP 257) sur tout, `mypy`/`flake8` propres
- [ ] Makefile (`install`, `run`, `debug`, `clean`, `lint`, `lint-strict`)
- [ ] README.md (toutes les sections exigées : description, instructions,
      resources + usage IA, architecture, chunking, retrieval, perf analysis,
      design decisions, challenges, example usage, + la phrase italique 42
      obligatoire en 1ère ligne)
- [ ] Validation finale : indexation < 5 min sur tout `vllm-0.10.1`, recherche
      < 90s pour 200 questions, recall@5 >= 80% (docs) / 50% (code) via la
      vraie moulinette

## Plus tard (bonus, seulement si mandatory 100% validé)

- [ ] Semantic embeddings (ex: `all-MiniLM-L6-v2`)
- [ ] Hybrid retrieval (lexical + semantic)
- [ ] Incremental indexing
- [ ] Caching
- [ ] Local HTTP API
