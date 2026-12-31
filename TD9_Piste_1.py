import os
import pandas as pd
from Corpus import Corpus

Corpus.reset_instance()
corpus = Corpus("Corpus climat")
corpus.load("data/corpus_climate.csv")

docs_hn = []
docs_arxiv = []
for doc in corpus.id2doc.values():
    if doc.getType() == "HackerNews":
        docs_hn.append(doc)
    elif doc.getType() == "Arxiv":
        docs_arxiv.append(doc)

def compter_mots(docs):
    compteur = {}
    for doc in docs:
        for mot in corpus.nettoyer_texte(doc.texte).split(" "):
            if mot != "":
                compteur[mot] = compteur.get(mot, 0) + 1
    return compteur

freq_hn = compter_mots(docs_hn)
freq_arxiv = compter_mots(docs_arxiv)

vocab_hn = set(freq_hn)
vocab_arxiv = set(freq_arxiv)

mots_communs = vocab_hn & vocab_arxiv
mots_spec_hn = vocab_hn - vocab_arxiv
mots_spec_arxiv = vocab_arxiv - vocab_hn

#test : 
print("Docs HN :", len(docs_hn))
print("Docs Arxiv :", len(docs_arxiv))
print("Mots communs :", len(mots_communs))
print("Specifiques HN :", len(mots_spec_hn))
print("Specifiques Arxiv :", len(mots_spec_arxiv))