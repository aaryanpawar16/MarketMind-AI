from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from app.core.config import settings

# Initialize Embeddings
# We use the same model defined in config to ensure consistency
embeddings = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL_NAME)

def get_vector_db():
    """
    Returns the ChromaDB instance.
    """
    return Chroma(
        collection_name="financial_news",
        embedding_function=embeddings,
        persist_directory=settings.CHROMA_PERSIST_DIR
    )