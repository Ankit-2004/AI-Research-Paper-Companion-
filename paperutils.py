from dotenv import load_dotenv
import os
from openai import OpenAI


load_dotenv()

client = OpenAI(api_key=os.getenv("API_KEY"))



def explain_topic(topic):
    prompt = f"Explain the AI research topic: {topic} in simple terms."
    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt
    )
    return response.output_text.strip()

def find_literature(topic):
    prompt = f"List and summarize key papers related to: {topic}."
    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt
    )
    return response.output_text.strip()

def analyze_gap(topic):
    prompt = f"Identify current research gaps in: {topic}."
    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt
    )
    return response.output_text.strip()

def generate_outline(topic):
    prompt = f"Create an outline for a research paper on: {topic}."
    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt
    )
    return response.output_text.strip()


from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
import uuid

def export_to_pdf(title, content):
    filename = f"{uuid.uuid4()}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph(title, styles['Title']),
        Spacer(1, 12),
        Paragraph(content, styles['BodyText'])
    ]
    doc.build(story)
    return filename



