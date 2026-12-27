
from uuid import uuid4

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.embeddings import embed_documents
from rag.vector_store import client, COLLECTION_NAME, create_collection


def process_pdf(file_path: str, user_id: str):

    # Load PDF
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    # Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    create_collection()

    # Process chunks in batches
    batch_size = 32

    for start in range(0, len(chunks), batch_size):

        batch = chunks[start:start + batch_size]

        texts = [chunk.page_content for chunk in batch]

        # Generate Gemini embeddings
        vectors = embed_documents(texts)

        points = []

        for chunk, vector in zip(batch, vectors):

            metadata = dict(chunk.metadata)
            metadata["user_id"] = str(user_id)

            points.append({
                "id": str(uuid4()),
                "vector": vector,
                "payload": {
                    "text": chunk.page_content,
                    "user_id": str(user_id),
                    "metadata": metadata
                }
            })

        # Store in Qdrant
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

    return len(chunks)
