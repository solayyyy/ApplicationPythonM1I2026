import pandas as pd
import re
from Corpus import Corpus
from Document import Document
from SearchEngine import SearchEngine
from tqdm import tqdm



corpus = Corpus("Discours US")
df = pd.read_csv("discours_US.csv", sep="\t")

print("Colonnes :", df.columns.tolist())
df.head()

df['speaker'].value_counts()

for index, row in df.iterrows():
    auteur = row['speaker']
    date = row['date']
    titre = row.get('descr', f"Discours {index}")
    url = row.get('link', "")
    texte = str(row['text'])

    phrases = re.split(r'(?<=[.!?])\s+', texte)

    for phrase in phrases:
            phrase_propre = phrase.strip()
            if len(phrase_propre) > 0:
                doc = Document(
                    titre=titre,
                    auteur=auteur,
                    date=date,
                    url=url,
                    texte=phrase_propre
                )
                corpus.add_document(doc)



#Plus les 3 tests
test1 = corpus.search("freedom", n_docs=5)
print("Résultats pour 'freedom' : ")
print(test1)


test2 = corpus.search("economy jobs", n_docs=5)
print("\nRésultats pour 'economy jobs' : ")
print(test2)


test3 = corpus.search("american people", n_docs=5)
print("\nRésultats pour 'american people' : ")
print(test3)

#test seaarch
resultats = corpus.search("CLINTON")
print("Exemples :", resultats[:])
print(corpus)
#test concorde
print(corpus.concorde("freedom", taille_contexte=25).head(5).to_string(index=False))

#initialisation de la fonction            
search_engine = SearchEngine(corpus)

for requete in ["freedom", "economy jobs", "american people"]:
    print(f"\nRésultats pour '{requete}' :")
    print(search_engine.search(requete, n_docs=5).to_string(index=False))