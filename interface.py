import pandas as pd
import re
from Corpus import Corpus
from Document import Document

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

#test
resultats = corpus.search("CLINTON")
print("Exemples :", resultats[:])
print(corpus)