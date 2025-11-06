from owlready2 import get_ontology, Thing
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import os

embeddings = OllamaEmbeddings(model="nomic-embed-text")

# Caminho do vetor store
db_location = "./app/db_llm"
add_documents = not os.path.exists(db_location)

# Carrega ontologia OWL
ontology_path = "./app/ontology.owl"
onto = get_ontology(ontology_path).load()

docs = []

for cls in onto.classes():
    label = cls.name
    comments = getattr(cls, "comment", [])
    definition = comments[0] if comments else ""
    page = f"Conceito: {label}\nDefinição: {definition}"
    docs.append(Document(page_content=page, metadata={"type": "concept", "id": label}))

for prop in onto.object_properties():
    pred_label = prop.name
    domains = prop.domain if prop.domain else [Thing]
    ranges = prop.range if prop.range else [Thing]
    for d in domains:
        for r in ranges:
            page = f"Relação: {d.name} --{pred_label}--> {r.name}"
            docs.append(Document(page_content=page))

for dp in onto.data_properties():
    pred_label = dp.name
    domains = dp.domain if dp.domain else [Thing]
    ranges = dp.range if dp.range else ["Literal"]
    for d in domains:
        for r in ranges:
            rng_label = r.__name__ if hasattr(r, "__name__") else str(r)
            page = f"Propriedade de dado: {pred_label} (domínio: {d.name}) -> alcance: {rng_label}"
            docs.append(Document(page_content=page))

# Inicializa base vetorial
db = Chroma(persist_directory=db_location, embedding_function=embeddings)
if add_documents:
    db.add_documents(documents=docs)

retriever = db.as_retriever()
