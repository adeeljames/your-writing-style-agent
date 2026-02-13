import os
import voyageai
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()

class VectorStorage:
    def __init__(self):
        self.vo = voyageai.Client(api_key=os.getenv("VOYAGE_API_KEY"))
        self.pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        self.index_name = os.getenv("PINECONE_INDEX_NAME")
        
        # Check if index exists, create if not (optional, but good for robustness)
        if self.index_name not in [idx.name for idx in self.pc.list_indexes()]:
            # Default to 1024 for voyage-2
            self.pc.create_index(
                name=self.index_name,
                dimension=1024,
                metric="cosine",
                spec={"serverless": {"cloud": "aws", "region": "us-east-1"}}
            )
        
        self.index = self.pc.Index(self.index_name)

    def get_embeddings(self, texts: list, model="voyage-2"):
        """Generates embeddings using Voyage AI."""
        result = self.vo.embed(texts, model=model, input_type="document")
        return result.embeddings

    def upsert_style_profile(self, user_id: str, profile_text: str, metadata: dict):
        """Stores the style profile vector in Pinecone."""
        vector = self.get_embeddings([profile_text])[0]
        self.index.upsert(
            vectors=[(user_id, vector, metadata)],
            namespace="style-profiles"
        )

    def query_style_profile(self, user_id: str):
        """Retrieves style profile metadata."""
        # Pinecone fetch by ID
        result = self.index.fetch(ids=[user_id], namespace="style-profiles")
        if result and "vectors" in result and user_id in result["vectors"]:
            return result["vectors"][user_id].get("metadata", {})
        return None
