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

#initialisation de la fonction            
search_engine = SearchEngine(corpus)

#Plus les 3 tests
test1 = search_engine.search("freedom", n_docs=5)
print("Résultats pour 'freedom' : ")
print(test1)


test2 = search_engine.search("economy jobs", n_docs=5)
print("\nRésultats pour 'economy jobs' : ")
print(test2)


test3 = search_engine.search("american people", n_docs=5)
print("\nRésultats pour 'american people' : ")
print(test3)

#test
resultats = corpus.search("CLINTON")
print("Exemples :", resultats[:])
print(corpus)