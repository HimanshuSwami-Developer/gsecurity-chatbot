import os
import chromadb

from sentence_transformers import SentenceTransformer

KB_FOLDER = "kb"

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="knowledge_base"
)

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

documents = []

metadatas = []

ids = []

doc_id = 0

for file in os.listdir(KB_FOLDER):

    path = os.path.join(KB_FOLDER, file)

    try:

        with open(path, "r", encoding="utf-8") as f:

            content = f.read()

            # SPLIT INTO CHUNKS
            chunks = [
                content[i:i+1000]
                for i in range(0, len(content), 1000)
            ]

            for chunk in chunks:

                documents.append(chunk)

                metadatas.append({
                    "source": file
                })

                ids.append(str(doc_id))

                doc_id += 1

    except Exception as e:

        print("ERROR:", e)

print("Creating embeddings...")

embeddings = model.encode(
    documents
).tolist()

collection.add(
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas,
    ids=ids
)

print("✅ Embeddings stored successfully")