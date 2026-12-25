
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .service import vectorstore


def process_pdf(file_path, user_id):

    loader = PyPDFLoader(file_path)

    documents = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    for chunk in chunks:
        chunk.metadata["user_id"] = str(user_id)

    vectorstore.add_documents(chunks)

    return len(chunks)
