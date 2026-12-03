import html
import json
import re
from datetime import datetime
import pandas as pd

from Author import Author
from Document import Document, DocumentFactory


class Corpus:
    """Classe gérant une collection de documents et d'auteurs (implémentée en Singleton)."""

    #Test patron de type Singleton 
    _instance = None

    def __new__(cls, nom: str = "Mon Corpus"):
        # Patron Singleton : garantit une instance unique du Corpus
        if cls._instance is None:
            cls._instance = super(Corpus, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, nom: str = "Mon Corpus"):
        if self._initialized:
            return
        self.nom = nom
        self.authors: dict[str, Author] = {}
        self.id2doc: dict[int, Document] = {}
        self.ndoc = 0
        self.naut = 0
        self._chaine_globale: str | None = None  # Cache pour la recherche (TD 6 - 1.1)
        self._initialized = True

    @classmethod
    def reset_instance(cls):
        """Permet de réinitialiser le Singleton (utile pour les tests unitaires ou le chargement)."""
        cls._instance = None

    def add_document(self, doc: Document):
        """Ajoute un document au corpus et met à jour le dictionnaire des auteurs."""
        # Filtre TD 3 (3.3) : ignorer les documents de moins de 20 caractères
        if len(doc.texte.strip()) < 20:
            return

        doc_id = self.ndoc
        self.id2doc[doc_id] = doc
        self.ndoc += 1
        self._chaine_globale = None  # Invalide le cache texte lors d'un ajout

        # Gestion de l'auteur principal
        nom_auteur = doc.auteur if doc.auteur else "Inconnu"
        if nom_auteur not in self.authors:
            self.authors[nom_auteur] = Author(nom_auteur)
            self.naut += 1
        self.authors[nom_auteur].add(doc_id, doc)

    def afficher_tri_date(self, n: int = 5):
        """Affiche les n premiers documents triés par date décroissante."""
        docs_tries = sorted(self.id2doc.values(), key=lambda d: d.date, reverse=True)
        print(f"--- Top {n} documents triés par date ---")
        for doc in docs_tries[:n]:
            date_str = doc.date.strftime("%Y-%m-%d") if isinstance(doc.date, datetime) else str(doc.date)
            print(f"[{date_str}] ({doc.getType()}) {doc.titre}")

    def afficher_tri_titre(self, n: int = 5):
        """Affiche les n premiers documents triés par ordre alphabétique du titre."""
        docs_tries = sorted(self.id2doc.values(), key=lambda d: d.titre.lower())
        print(f"--- Top {n} documents triés par titre ---")
        for doc in docs_tries[:n]:
            print(f"({doc.getType()}) {doc.titre}")

    def afficher_articles(self):
        """Affiche tous les articles du corpus avec leur source via getType() (TD 5 - 3.2)."""
        print(f"--- Liste des articles du corpus '{self.nom}' ---")
        for doc_id, doc in self.id2doc.items():
            print(f"[{doc_id}] ({doc.getType()}) {doc.titre}")

    def stats_auteur(self, nom_auteur: str):
        """Affiche le nombre de documents et la taille moyenne pour un auteur donné (TD 4 - 2.4)."""
        if nom_auteur in self.authors:
            auteur = self.authors[nom_auteur]
            print(f"Auteur : {auteur.name}")
            print(f"Nombre de documents produits : {auteur.ndoc}")
            print(f"Taille moyenne des documents : {auteur.taille_moyenne_documents():.2f} caractères")
        else:
            print(f"L'auteur '{nom_auteur}' n'a pas été trouvé dans le corpus.")

    def save(self, filepath: str):
        """Sauvegarde le corpus sur le disque au format CSV (séparateur tabulation)."""
        rows = []
        for doc_id, doc in self.id2doc.items():
            # Sérialisation des attributs spécifiques selon la classe fille
            extra = {}
            if doc.getType() == "HackerNews":
                extra["nb_commentaires"] = doc.get_nb_commentaires()
            elif doc.getType() == "Arxiv":
                extra["co_auteurs"] = doc.get_co_auteurs()

            rows.append({
                "id": doc_id,
                "titre": doc.titre,
                "auteur": doc.auteur,
                "date": doc.date.isoformat() if isinstance(doc.date, datetime) else str(doc.date),
                "url": doc.url,
                "texte": doc.texte.replace("\t", " ").replace("\n", " "),
                "origine": doc.getType(),
                "extra": json.dumps(extra)
            })

        df = pd.DataFrame(rows)
        df.to_csv(filepath, sep="\t", index=False, encoding="utf-8")

    def load(self, filepath: str):
        """Charge un corpus depuis un fichier CSV tabulé."""
        df = pd.read_csv(filepath, sep="\t", encoding="utf-8")
        self.authors.clear()
        self.id2doc.clear()
        self.ndoc = 0
        self.naut = 0
        self._chaine_globale = None

        for _, row in df.iterrows():
            date_obj = datetime.fromisoformat(str(row["date"]))
            extra = json.loads(row["extra"]) if pd.notna(row["extra"]) else {}
            doc = DocumentFactory.create_document(
                source=str(row["origine"]),
                titre=str(row["titre"]),
                auteur=str(row["auteur"]),
                date=date_obj,
                url=str(row["url"]),
                texte=str(row["texte"]),
                **extra
            )
            self.add_document(doc)

    # =========================================================================
    # TD 6 : Analyse du contenu textuel (Expressions régulières & Statistiques)
    # =========================================================================

    def _construire_chaine_globale(self):
        """Concatène tous les textes en une seule chaîne (mise en cache)."""
        if self._chaine_globale is None:
            self._chaine_globale = " ".join(doc.texte for doc in self.id2doc.values())

    def search(self, mot_clef: str) -> list[str]:
        """Retourne les passages contenant le mot-clé (TD 6 - 1.1)."""
        self._construire_chaine_globale()
        pattern = re.compile(rf".{{0,40}}\b{re.escape(mot_clef)}\b.{{0,40}}", re.IGNORECASE)
        return pattern.findall(self._chaine_globale)

    def concorde(self, expression: str, taille_contexte: int = 30) -> pd.DataFrame:
        """Construit un concordancier sous forme de DataFrame pandas (TD 6 - 1.2)."""
        self._construire_chaine_globale()
        pattern = re.compile(
            rf"(.{{0,{taille_contexte}}})(\b{re.escape(expression)}\b)(.{{0,{taille_contexte}}})",
            re.IGNORECASE
        )
        resultats = []
        for match in pattern.finditer(self._chaine_globale):
            resultats.append({
                "contexte gauche": match.group(1),
                "motif trouvé": match.group(2),
                "contexte droit": match.group(3)
            })
        return pd.DataFrame(resultats)

    #Partie 2.1 TD6
    @staticmethod
    def supprimer_balises(texte: str) -> str:
        """Remplace toutes les balises HTML par des espaces (TD 6 - 2.1)."""
        texte_unescaped = html.unescape(texte)
        return re.sub(r"<[^>]+>", " ", texte_unescaped)

    #Nettoyage du texte TD 6 - 2.2
    def nettoyer_texte(self, texte: str) -> str:
        """Applique la chaîne de nettoyage complète sur un texte (TD 6 - 2.2)."""
        texte = self.supprimer_balises(texte)
        texte = texte.lower()
        texte = texte.replace("\n", " ").replace("\r", " ")
        # Remplacement de la ponctuation et des chiffres par des espaces
        texte = re.sub(r"[^a-z\s]", " ", texte)
        # Réduction des espaces multiples
        texte = re.sub(r"\s+", " ", texte).strip()
        return texte

    def stats(self, n: int = 10) -> pd.DataFrame:
        
        #TD6 Partie 2.3 : Statistiques textuelles (fréquence des mots et fréquence des documents)
        term_freq: dict[str, int] = {}
        doc_freq: dict[str, int] = {}

        for doc in self.id2doc.values():
            texte_propre = self.nettoyer_texte(doc.texte)
            mots = texte_propre.split(" ")
            mots_uniques_doc = set()

            for mot in mots:
                if not mot:
                    continue
                term_freq[mot] = term_freq.get(mot, 0) + 1
                mots_uniques_doc.add(mot)

            for mot in mots_uniques_doc:
                doc_freq[mot] = doc_freq.get(mot, 0) + 1

        # Construction du tableau freq avec pandas TD6 Partie 2.4
        data = [
            {"mot": mot, "term_frequency": tf, "document_frequency": doc_freq[mot]}
            for mot, tf in term_freq.items()
        ]
        df_freq = pd.DataFrame(data)
        if not df_freq.empty:
            df_freq = df_freq.sort_values(by="term_frequency", ascending=False).reset_index(drop=True)

        print(f"Nombre de mots différents dans le corpus : {len(df_freq)}")
        print(f"\nTop {n} des mots les plus fréquents :")
        print(df_freq.head(n).to_string(index=False))

        return df_freq

    def __repr__(self) -> str:
        return f"<Corpus '{self.nom}' : {self.ndoc} documents, {self.naut} auteurs>"

    