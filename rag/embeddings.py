
from google import genai
from google.genai import types

from core.config import settings

client = genai.Client(
    api_key=settings.gemini_api_key
)

MODEL = "gemini-embedding-001"
DIMENSIONS = 768


def embed_documents(texts: list[str]):
    response = client.models.embed_content(
        model=MODEL,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=DIMENSIONS
        )
    )

    return [item.values for item in response.embeddings]


def embed_query(text: str):
    response = client.models.embed_content(
        model=MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=DIMENSIONS
        )
    )

    return response.embeddings[0].values
