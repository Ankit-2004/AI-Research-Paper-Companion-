import os
from openai import OpenAI
import gradio as gr
from dotenv import load_dotenv
from PyPDF2 import PdfReader


load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)


pdf_memory = {"text": ""}


def extract_pdf_text(pdf_file):
    if pdf_file is None:
        return "Please upload a valid PDF."
    try:
        reader = PdfReader(pdf_file)
        all_text = ""
        for page in reader.pages:
            text = page.extract_text()
            if text:
                all_text += text
        pdf_memory["text"] = all_text
        return " PDF uploaded and processed successfully."
    except Exception as e:
        return f" Error reading PDF: {str(e)}"


def process_query(user_query):
    if not user_query.strip():
        return "Please enter a research-related question."

    if pdf_memory["text"]:
        prompt = (
            f"You are an AI assistant helping with a research paper.\n\n"
            f"Here is the paper content:\n\n{pdf_memory['text'][:12000]}\n\n"
            f"Now answer the following query:\n{user_query}"
        )
    else:
        prompt = user_query

    try:
        response = client.responses.create(
            model="gpt-4o-mini",  
            input=prompt
        )
        return response.output_text.strip()
    except Exception as e:
        return f" Error: {str(e)}"


with gr.Blocks(title="AI Research Paper Companion") as demo:
    gr.Markdown("#AI Research Paper Companion (OpenAI-powered)")
    gr.Markdown("Upload your PDF and ask anything related to it — summaries, concepts, comparisons, keywords, translations!")

    with gr.Row():
        pdf_input = gr.File(label=" Upload Research Paper (PDF)", file_types=[".pdf"])
        upload_btn = gr.Button("Process PDF")

    upload_output = gr.Textbox(label=" Upload Status")

    query_input = gr.Textbox(lines=3, label=" Ask a Question")
    query_output = gr.Textbox(lines=15, label="💡 OpenAI's Answer")

    ask_btn = gr.Button(" Get Answer")

    upload_btn.click(fn=extract_pdf_text, inputs=pdf_input, outputs=upload_output)
    ask_btn.click(fn=process_query, inputs=query_input, outputs=query_output)


if __name__ == "__main__":
    demo.launch()
