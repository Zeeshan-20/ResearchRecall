import sys
sys.path.insert(0, "src")

import gradio as gr
from research_agents import research, ask


async def research_with_status(topic):
    if not topic.strip():
        yield "Please type a topic first."
        return
    yield f"⏳ **Researching:** {topic}\n\nSearching the web, picking facts and storing them. This takes about a minute..."
    try:
        facts = await research(topic)
        yield f"✅ **Stored these facts about:** {topic}\n\n{facts}"
    except Exception as error:
        yield f"❌ Something went wrong: {error}"


async def ask_with_status(question):
    if not question.strip():
        yield "Please type a question first."
        return
    yield "🔎 Searching the knowledge base..."
    try:
        answer = await ask(question)
        yield f"💬 {answer}"
    except Exception as error:
        yield f"❌ Something went wrong: {error}"


with gr.Blocks(title="Research and Recall") as demo:
    gr.Markdown("# Research and Recall")

    with gr.Tab("Research"):
        topic_box = gr.Textbox(label="Topic to research")
        with gr.Row():
            research_btn = gr.Button("Research and store", variant="primary")
            research_clear = gr.ClearButton()
        facts_box = gr.Markdown()
        research_btn.click(research_with_status, topic_box, facts_box)
        research_clear.add([topic_box, facts_box])

    with gr.Tab("Ask"):
        question_box = gr.Textbox(label="Your question")
        with gr.Row():
            ask_btn = gr.Button("Ask", variant="primary")
            ask_clear = gr.ClearButton()
        answer_box = gr.Markdown()
        ask_btn.click(ask_with_status, question_box, answer_box)
        ask_clear.add([question_box, answer_box])

    # with gr.Tab("Research"):
    #     topic_box = gr.Textbox(label="Topic to research")
    #     research_btn = gr.Button("Research and store")
    #     facts_box = gr.Markdown()
    #     research_btn.click(research_with_status, topic_box, facts_box)
    #     gr.ClearButton([topic_box, facts_box])

    # with gr.Tab("Ask"):
    #     question_box = gr.Textbox(label="Your question")
    #     ask_btn = gr.Button("Ask")
    #     answer_box = gr.Markdown()
    #     ask_btn.click(ask_with_status, question_box, answer_box)
    #     gr.ClearButton([question_box, answer_box])

demo.launch(share=True)
