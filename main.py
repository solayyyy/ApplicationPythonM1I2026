import json
import os
import urllib.parse
import urllib.request
from datetime import datetime
import xmltodict

from Corpus import Corpus
from Document import DocumentFactory
from test_td5 import verifier_td5

def recuperer_hackernews(thematique: str, limite: int = 50) -> list:
    """Interroge l'API Algolia de Hacker News et retourne une liste de HackerNewsDocument."""
    params = urllib.parse.urlencode({"query": thematique, "hitsPerPage": limite})
    url = f"https://hn.algolia.com/api/v1/search?{params}"

    req = urllib.request.urlopen(url)
    data = json.loads(req.read().decode("utf-8"))

    documents = []
    for hit in data.get("hits", []):
        titre = hit.get("title") or hit.get("story_title") or "Sans titre"
        auteur = hit.get("author") or "Inconnu"
        # Fallback sur le titre si story_text est absent (TD 3 - 1.1)
        texte = hit.get("story_text") or hit.get("comment_text") or titre
        doc_url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
        nb_comments = hit.get("num_comments") or 0

        date_str = hit.get("created_at", "")
        try:
            date_obj = datetime.fromisoformat(date_str.replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            date_obj = datetime.now()

        doc = DocumentFactory.create_document(
            source="hackernews",
            titre=titre,
            auteur=auteur,
            date=date_obj,
            url=doc_url,
            texte=texte,
            nb_commentaires=nb_comments
        )
        documents.append(doc)
    return documents


def recuperer_arxiv(thematique: str, limite: int = 50) -> list:
    """Interroge l'API d'Arxiv et retourne une liste d'ArxivDocument."""
    params = urllib.parse.urlencode({
        "search_query": f"all:{thematique}",
        "start": 0,
        "max_results": limite
    })
    url = f"http://export.arxiv.org/api/query?{params}"

    req = urllib.request.urlopen(url)
    xml_data = req.read().decode("utf-8")
    parsed = xmltodict.parse(xml_data)

    entries = parsed.get("feed", {}).get("entry", [])
    # Si un seul résultat est retourné, xmltodict renvoie un dict au lieu d'une liste (TD 3 - 1.2)
    if isinstance(entries, dict):
        entries = [entries]

    documents = []
    for entry in entries:
        titre = entry.get("title", "Sans titre").replace("\n", " ").strip()
        texte = entry.get("summary", "").replace("\n", " ").strip()
        doc_url = entry.get("id", "")

        # Gestion de l'auteur principal et des co-auteurs (TD 5 - 2.1)
        raw_authors = entry.get("author", [])
        if isinstance(raw_authors, dict):
            raw_authors = [raw_authors]
        noms_auteurs = [a.get("name", "Inconnu") for a in raw_authors]
        auteur_principal = noms_auteurs[0] if noms_auteurs else "Inconnu"
        co_auteurs = noms_auteurs[1:] if len(noms_auteurs) > 1 else []

        date_str = entry.get("published", "")
        try:
            date_obj = datetime.fromisoformat(date_str.replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            date_obj = datetime.now()

        doc = DocumentFactory.create_document(
            source="arxiv",
            titre=titre,
            auteur=auteur_principal,
            date=date_obj,
            url=doc_url,
            texte=texte,
            co_auteurs=co_auteurs
        )
        documents.append(doc)
    return documents


if __name__ == "__main__":

    #verif td5
    verifier_td5()

    # Chemin multi-plateforme (respect des consignes du rapport)
    dossier_data = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(dossier_data, exist_ok=True)
    fichier_corpus = os.path.join(dossier_data, "corpus_climate.csv")

    corpus = Corpus("Corpus Climat")

    # Chargement depuis le disque si déjà téléchargé, sinon interrogation des APIs
    if os.path.exists(fichier_corpus):
        print("Chargement du corpus depuis le disque...")
        corpus.load(fichier_corpus)
    else:
        print("Interrogation des APIs Hacker News et Arxiv...")
        docs_hn = recuperer_hackernews("climate", limite=30)
        docs_arxiv = recuperer_arxiv("climate", limite=30)

        for d in docs_hn + docs_arxiv:
            corpus.add_document(d)

        corpus.save(fichier_corpus)
        print(f"Corpus sauvegardé dans {fichier_corpus}")

    # Vérifications TD 4 & TD 5
    print("\n" + repr(corpus))
    corpus.afficher_tri_date(n=5)
    print()
    corpus.afficher_tri_titre(n=5)

    print("\nExemples d'auteurs disponibles :", list(corpus.authors.keys())[:5])
    nom_recherche = input("Entrez le nom d'un auteur pour voir ses statistiques : ").strip()
    corpus.stats_auteur(nom_recherche)

    # Vérifications TD 6
    print("\n--- Recherche du mot 'climate' ---")
    passages = corpus.search("climate")
    for p in passages[:3]:
        print(f"  ...{p}...")

    print("\n--- Concordancier pour 'energy' ---")
    df_concorde = corpus.concorde("energy", taille_contexte=25)
    print(df_concorde.head(5).to_string(index=False))

    print("\n--- Statistiques textuelles ---")
    corpus.stats(n=10)


    #TD7 1.1
    mots_uniques = set()
    compteur_occurrences = {}   

    for doc in corpus.id2doc.values():
        texte_propre = corpus.nettoyer_texte(doc.texte)
        mots = texte_propre.split(" ")

        for mot in mots:
            if mot:
                mots_uniques.add(mot)
                compteur_occurrences[mot] = compteur_occurrences.get(mot, 0) + 1

    vocab = {}
    for identifiant, mot in enumerate(sorted(mots_uniques)):
        vocab[mot] = {
            "id": identifiant,
            "total_occ": compteur_occurrences[mot]
        }

    print(f"\nNombre de mots dans vocab : {len(vocab)}")
    for mot in list(vocab.keys())[:5]:
        print(f"Mot : '{mot}', ID : {vocab[mot]['id']}")