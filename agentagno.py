import os
from agno.agent import Agent
from agno.models.groq import Groq
from dotenv import load_dotenv

load_dotenv()

class StyleEngine:
    def __init__(self):
        self.model = Groq(id="llama-3.3-70b-versatile")
        
    def analyze_style(self, sample_texts: list) -> str:
        """Analyzes the writing style of provided samples."""
        combined_text = "\n---\n".join(sample_texts)
        
        analyzer = Agent(
            model=self.model,
            instructions=[
                "You are an expert linguistic analyst. Analyze the provided writing samples.",
                "Identify the following characteristics:",
                "1. Tone (e.g., formal, casual, authoritative, empathetic)",
                "2. Average sentence length and complexity",
                "3. Use of vocabulary (e.g., simple, academic, technical, jargon-heavy)",
                "4. Paragraph structure and flow",
                "5. Common phrases, idioms, or rhetorical patterns",
                "Provide a comprehensive style profile in a structured format.",
                "Also suggest 3 content goals for someone writing in this style."
            ],
            markdown=True
        )
        
        response = analyzer.run(f"Analyze this writing style:\n\n{combined_text}")
        return response.content

    def generate_content(self, topic: str, content_type: str, style_profile: str) -> str:
        """Generates content in the user's specific writing style."""
        writer = Agent(
            model=self.model,
            instructions=[
                "You are a professional writer tasked with mimicking a specific writing style.",
                f"You must write a {content_type} about the given topic.",
                "CRITICAL: You must strictly adhere to the provided style profile below.",
                "Match the tone, sentence structure, and vocabulary exactly.",
                "Do NOT use generic AI writing patterns. Be authentic to the analyzed style.",
                f"STYLE PROFILE:\n{style_profile}"
            ],
            markdown=True
        )
        
        response = writer.run(f"Write a {content_type} about: {topic}")
        return response.content
