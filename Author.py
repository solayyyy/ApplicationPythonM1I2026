from Document import Document


class Author:
    """Classe représentant un auteur et sa production documentaire."""

    def __init__(self, name: str):
        self.name = name
        self.ndoc = 0
        self.production: dict[int, Document] = {}

    def add(self, doc_id: int, document: Document):
        """Ajoute un document à la production de l'auteur."""
        if doc_id not in self.production:
            self.production[doc_id] = document
            self.ndoc += 1

    def taille_moyenne_documents(self) -> float:
        """Calcule la taille moyenne (en caractères) des documents de l'auteur."""
        if self.ndoc == 0:
            return 0.0
        total_caracteres = sum(len(doc.texte) for doc in self.production.values())
        return total_caracteres / self.ndoc

    def __str__(self) -> str:
        return f"Auteur : {self.name} ({self.ndoc} document(s))"