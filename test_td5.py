from datetime import datetime
from Corpus import Corpus
from Document import HackerNewsDocument, ArxivDocument


def verifier_td5():
    # --- 4.1 : Test du patron Singleton ---
    Corpus.reset_instance()
    corpus1 = Corpus("Premier Corpus")
    corpus2 = Corpus("Second Corpus")
    assert corpus1 is corpus2, "Erreur : le Singleton a créé deux instances différentes !"
    print("4.1 Singleton validé : corpus1 et corpus2 sont bien la même instance.")

    # --- 3.1 : Test du polymorphisme (ajout des deux classes filles) ---
    doc_hn = HackerNewsDocument(
        titre="Nouvelle batterie solaire",
        auteur="alice",
        date=datetime(2026, 5, 10),
        url="https://news.ycombinator.com/item?id=1",
        texte="Ceci est un post Hacker News de plus de vingt caractères.",
        nb_commentaires=42
    )
    doc_arxiv = ArxivDocument(
        titre="Quantum Solar Cells",
        auteur="Dr. Bob",
        date=datetime(2026, 5, 11),
        url="https://arxiv.org/abs/2605.0001",
        texte="Ceci est un résumé scientifique Arxiv de plus de vingt caractères.",
        co_auteurs=["Dr. Charlie"]
    )

    corpus1.add_document(doc_hn)
    corpus1.add_document(doc_arxiv)
    print(f"3.1 Polymorphisme validé : {corpus1.ndoc} documents ajoutés sans modifier Corpus.")

    # --- 3.2 : Affichage des articles avec leur source via getType() ---
    print("3.2 Liste des articles avec leur source :")
    corpus1.afficher_articles()

    # Réinitialisation pour laisser le Singleton propre pour la suite du programme
    Corpus.reset_instance()