import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from tqdm import tqdm

from Corpus import Corpus


class SearchEngine:
    #Classe SearchEngine pour gérer la recherche de documents dans un corpus, avec construction automatique du vocabulaire et des matrices TF et TFxIDF.

    def __init__(self, corpus: Corpus):
        self.corpus = corpus
        self.vocab: dict[str, dict[str, int]] = {}
        self.mat_TF: csr_matrix | None = None
        self.mat_TFxIDF: csr_matrix | None = None

        # Construction automatique du vocabulaire et des matrices à l'instanciation (Partie 3)
        self._construire_vocab()
        self._construire_mat_TF()
        self._calculer_stats_vocab()
        self._construire_mat_TFxIDF()

    def _construire_vocab(self):
        #TD7 1.1
        mots_uniques = set()
        for doc in self.corpus.id2doc.values():
            texte_propre = self.corpus.nettoyer_texte(doc.texte)
            for mot in texte_propre.split(" "):
                if mot:
                    mots_uniques.add(mot)

        for idx, mot in enumerate(sorted(mots_uniques)):
            self.vocab[mot] = {
                "id": idx,
                "total_occ": 0,
                "doc_occ": 0
            }

    def _construire_mat_TF(self):
        #TD7 1.2
        nb_docs = len(self.corpus.id2doc)
        nb_mots = len(self.vocab)

        # Listes pour construire efficacement la csr_matrix (lignes, colonnes, valeurs)
        rows = []
        cols = []
        data = []

        self._doc_ids = list(self.corpus.id2doc.keys())

        for row_idx, doc_id in enumerate(tqdm(self._doc_ids, desc="Construction de la matrice TF")):
            doc = self.corpus.id2doc[doc_id]
            texte_propre = self.corpus.nettoyer_texte(doc.texte)

            # Comptage des occurrences des mots dans ce document
            counts_doc: dict[int, int] = {}
            for mot in texte_propre.split(" "):
                if mot in self.vocab:
                    col_idx = self.vocab[mot]["id"]
                    counts_doc[col_idx] = counts_doc.get(col_idx, 0) + 1

            for col_idx, count in counts_doc.items():
                rows.append(row_idx)
                cols.append(col_idx)
                data.append(count)

        self.mat_TF = csr_matrix((data, (rows, cols)), shape=(nb_docs, nb_mots), dtype=np.float64)

    def _calculer_stats_vocab(self):
        #TD7 1.3
        if self.mat_TF is None:
            return

        # Somme des colonnes -> nombre total d'occurrences de chaque mot dans le corpus
        total_occ_vec = np.asarray(self.mat_TF.sum(axis=0)).flatten()
        # Nombre de valeurs non nulles par colonne -> nombre de documents contenant chaque mot
        doc_occ_vec = np.asarray((self.mat_TF > 0).sum(axis=0)).flatten()

        for mot, infos in self.vocab.items():
            idx = infos["id"]
            infos["total_occ"] = int(total_occ_vec[idx])
            infos["doc_occ"] = int(doc_occ_vec[idx])

    def _construire_mat_TFxIDF(self):
        #TD7 1.4 
        if self.mat_TF is None:
            return

        nb_docs = self.mat_TF.shape[0]
        # Récupération du vecteur DF (doc_occ) aligné sur les colonnes
        df_vec = np.array([infos["doc_occ"] for infos in self.vocab.values()], dtype=np.float64)

        # Formule IDF : log(N / (DF + 1e-10)) pour éviter toute division par zéro
        idf_vec = np.log(nb_docs / np.maximum(df_vec, 1.0))

        # Multiplication de chaque colonne de mat_TF par son poids IDF
        self.mat_TFxIDF = self.mat_TF.multiply(idf_vec).tocsr()

    def search(self, requete: str, n_docs: int = 5) -> pd.DataFrame:
        #TD7 1.5
        if self.mat_TFxIDF is None or len(self.vocab) == 0:
            return pd.DataFrame()

        # 1. Nettoyage et vectorisation de la requête sur le vocabulaire du corpus
        requete_propre = self.corpus.nettoyer_texte(requete)
        mots_req = [m for m in requete_propre.split(" ") if m in self.vocab]

        if not mots_req:
            print("Aucun mot de la requête n'est présent dans le vocabulaire du corpus.")
            return pd.DataFrame()

        vec_req = np.zeros(len(self.vocab), dtype=np.float64)
        for mot in mots_req:
            vec_req[self.vocab[mot]["id"]] += 1.0

        # 2. Calcul de la similarité cosinus entre vec_req et chaque ligne de mat_TFxIDF
        # Produit scalaire : (N_docs x N_mots) @ (N_mots,) -> (N_docs,)
        produits_scalaires = self.mat_TFxIDF.dot(vec_req)

        # Normes L2 de la requête et de chaque document
        norme_req = np.linalg.norm(vec_req)
        normes_docs = np.sqrt(np.asarray(self.mat_TFxIDF.power(2).sum(axis=1)).flatten())

        denominateur = normes_docs * norme_req
        # Division sécurisée (évite NaN si un document a une norme nulle)
        scores = np.divide(
            produits_scalaires,
            denominateur,
            out=np.zeros_like(produits_scalaires),
            where=denominateur != 0
        )

        # 3. Tri des scores décroissants et sélection des n_docs meilleurs résultats
        indices_tries = np.argsort(scores)[::-1]

        resultats = []
        for idx in indices_tries:
            score = scores[idx]
            if score <= 0:
                break
            doc_id = self._doc_ids[idx]
            doc = self.corpus.id2doc[doc_id]
            resultats.append({
                "id": doc_id,
                "score": round(float(score), 4),
                "source": doc.getType(),
                "titre": doc.titre,
                "auteur": doc.auteur,
                "url": doc.url
            })
            if len(resultats) >= n_docs:
                break

        return pd.DataFrame(resultats)