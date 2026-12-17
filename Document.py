from datetime import datetime


class Document:
    """Classe mère représentant un document générique du corpus."""

    def __init__(self, titre: str, auteur: str, date: datetime, url: str, texte: str):
        self.titre = titre
        self.auteur = auteur
        self.date = date
        self.url = url
        self.texte = texte
        self.type = "Document"

    def afficher_infos(self):
        #Affiche l'ensemble des métadonnées et un extrait du document
        date_str = self.date.strftime("%Y-%m-%d") if isinstance(self.date, datetime) else str(self.date)
        print(f"Titre   : {self.titre}")
        print(f"Auteur  : {self.auteur}")
        print(f"Date    : {date_str}")
        print(f"URL     : {self.url}")
        print(f"Type    : {self.getType()}")
        print(f"Texte   : {self.texte[:150]}...")

    def getType(self) -> str:
        """Retourne le type de document."""
        return self.type

    def __str__(self) -> str:
        """Représentation digeste de l'instance (son titre)."""
        return self.titre


class HackerNewsDocument(Document):
    #Classe fille représentant un Hacker News.

    #TD5 Partie 1.1.1
    def __init__(self, titre: str, auteur: str, date: datetime, url: str, texte: str, nb_commentaires: int = 0):
        super().__init__(titre, auteur, date, url, texte)
        self.nb_commentaires = nb_commentaires
        self.type = "HackerNews"

    #TD5 Partie 1.1.2
    def get_nb_commentaires(self) -> int:
        return self.nb_commentaires

    def set_nb_commentaires(self, nb: int):
        self.nb_commentaires = nb

    def getType(self) -> str:
        return self.type

    #TD5 Partie 1.1.3
    def __str__(self) -> str:
        return f"[HackerNews] {self.titre} ({self.nb_commentaires} commentaires)"


class ArxivDocument(Document):
    #Classe fille Arxiv.

    #TD5 Partie 2.1.1
    def __init__(self, titre: str, auteur: str, date: datetime, url: str, texte: str, co_auteurs: list[str] | None = None):
        super().__init__(titre, auteur, date, url, texte)
        self.co_auteurs = co_auteurs if co_auteurs is not None else []
        self.type = "Arxiv"

    #TD5 Partie 2.1.2
    def get_co_auteurs(self) -> list[str]:
        return self.co_auteurs

    def set_co_auteurs(self, co_auteurs: list[str]):
        self.co_auteurs = co_auteurs

    def getType(self) -> str:
        return self.type

    #TD5 Partie 2.1.3
    def __str__(self) -> str:
        co_aut_str = f" (+ {len(self.co_auteurs)} co-auteurs)" if self.co_auteurs else ""
        return f"[Arxiv] {self.titre}{co_aut_str}"


class DocumentFactory:
    #TD5 Partie 4.2 Générateur de documents (Factory Pattern)

    @staticmethod
    def create_document(source: str, titre: str, auteur: str, date: datetime, url: str, texte: str, **kwargs) -> Document:
        source_clean = source.lower().strip()
        if source_clean == "hackernews":
            nb_comments = kwargs.get("nb_commentaires", 0)
            return HackerNewsDocument(titre, auteur, date, url, texte, nb_comments)
        elif source_clean == "arxiv":
            co_auteurs = kwargs.get("co_auteurs", [])
            return ArxivDocument(titre, auteur, date, url, texte, co_auteurs)
        else:
            return Document(titre, auteur, date, url, texte)