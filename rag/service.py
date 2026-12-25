
import os

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_google_genai import ChatGoogleGenerativeAI
from pinecone import Pinecone
from langchain_core.prompts import ChatPromptTemplate


load_dotenv()


# Embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# Pinecone
pc = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

index = pc.Index("ragdemo")

vectorstore = PineconeVectorStore(
    index=index,
    embedding=embedding_model
)


# Prompt
prompt = ChatPromptTemplate.from_template("""
Answer the question using only the information provided in the context.

If the answer cannot be found in the context, say:
"I don't know based on the provided documents."

Question:
{question}

Context:
{context}
""")


# Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GEMINI_API_KEY")
)


# Ask question with user-specific retrieval
def ask_question(question, user_id: str):

    retriever = vectorstore.as_retriever(
        search_kwargs={
            "k": 3,
            "filter": {
                "user_id": user_id
            }
        }
    )

    documents = retriever.invoke(question)

    context = ""

    for doc in documents:
        context += doc.page_content + "\n\n"

    chain = prompt | llm

    response = chain.invoke({
        "question": question,
        "context": context
    })

    return response.content
