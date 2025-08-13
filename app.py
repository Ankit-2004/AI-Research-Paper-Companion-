import gradio as gr
from fpdf import FPDF
from openai import OpenAI
import os
import PyPDF2


API_KEY = os.getenv("_API_KEY", "your_api_key")
client = OpenAI(api_key=API_KEY)


def sanitize_text(text):
    return text.encode("latin-1", "replace").decode("latin-1")


def extract_text_from_pdf(pdf_file):
    if pdf_file is None:
        return ""
    try:
        reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text[:3000]  
    except Exception as e:
        return f"Error reading PDF: {e}"


def generate_with_openai(prompt):
    response = client.chat.completions.create(
        model="gpt-4o-mini", 
        messages=[
            {"role": "system", "content": "You are an expert research assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    return (response.choices[0].message.content or "").strip()


def explain_topic(topic, pdf_file=None):
    pdf_text = extract_text_from_pdf(pdf_file)
    prompt = f"Explain the research topic: {topic} in a concise and understandable manner."
    if pdf_text:
        prompt += f"\n\nAlso, consider the following context extracted from a PDF:\n{pdf_text}"
    return generate_with_openai(prompt)

def find_literature(topic):
    prompt = f"List 5 recent and relevant research papers on the topic: {topic}, with a one-line summary for each."
    return generate_with_openai(prompt)

def analyze_gaps(topic):
    prompt = f"Analyze the topic '{topic}' and identify 3 key research gaps or unanswered questions."
    return generate_with_openai(prompt)

def suggest_outline(topic):
    prompt = f"Suggest a possible research paper outline for the topic: {topic}."
    return generate_with_openai(prompt)

def export_to_pdf(topic, summary, papers, gaps, outline):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", size=12)


    topic = sanitize_text(topic)
    summary = sanitize_text(summary)
    papers = sanitize_text(papers)
    gaps = sanitize_text(gaps)
    outline = sanitize_text(outline)

    pdf.multi_cell(0, 10, f"Research Paper Companion Report\n\nTopic: {topic}\n\n")
    pdf.multi_cell(0, 10, f"1. Topic Explanation:\n{summary}\n\n")
    pdf.multi_cell(0, 10, f"2. Literature:\n{papers}\n\n")
    pdf.multi_cell(0, 10, f"3. Research Gaps:\n{gaps}\n\n")
    pdf.multi_cell(0, 10, f"4. Suggested Outline:\n{outline}\n")

    filepath = f"{topic.replace(' ', '_')}_research_report.pdf"
    pdf.output(filepath)
    return filepath


def run_companion(topic, uploaded_pdf):
    summary = explain_topic(topic, uploaded_pdf)
    papers = find_literature(topic)
    gaps = analyze_gaps(topic)
    outline = suggest_outline(topic)
    pdf_path = export_to_pdf(topic, summary, papers, gaps, outline)
    return summary, papers, gaps, outline, pdf_path


with gr.Blocks(title="AI Research Paper Companion (OpenAI)") as demo:
    gr.Markdown("#  AI Research Paper Companion\nPowered by OpenAI GPT")

    topic_input = gr.Textbox(label="Enter your Research Topic")
    pdf_input = gr.File(label="Optional: Upload a PDF for Context (e.g., paper, notes)", type="filepath")



    submit_btn = gr.Button("Generate Insights")

    summary_output = gr.Textbox(label="Topic Explanation")
    papers_output = gr.Textbox(label="Relevant Literature")
    gaps_output = gr.Textbox(label="Research Gaps")
    outline_output = gr.Textbox(label="Suggested Outline")
    pdf_file = gr.File(label="Download PDF Report")

    submit_btn.click(
        fn=run_companion,
        inputs=[topic_input, pdf_input],
        outputs=[summary_output, papers_output, gaps_output, outline_output, pdf_file]
    )

if __name__ == "__main__":
    demo.launch()




