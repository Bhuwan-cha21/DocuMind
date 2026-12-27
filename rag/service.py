
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from qdrant_client import models

from rag.embeddings import embed_query
from rag.vector_store import client, COLLECTION_NAME

from core.config import settings


prompt = ChatPromptTemplate.from_template("""
Answer the question using only the information provided in the context.

If the answer cannot be found in the context, say:
"I don't know based on the provided documents."

Question:
{question}

Context:
{context}
""")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=settings.gemini_api_key
)


def ask_question(question: str, user_id: str):

    # Convert question into embedding
    query_vector = embed_query(question)

    # Search Qdrant
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="user_id",
                    match=models.MatchValue(value=str(user_id))
                )
            ]
        ),
        limit=3,
        with_payload=True
    )

    # Extract retrieved text
    context = "\n\n".join(
        point.payload["text"]
        for point in results.points
    )

    # Generate answer
    chain = prompt | llm

    response = chain.invoke({
        "question": question,
        "context": context
    })

    return response.content
