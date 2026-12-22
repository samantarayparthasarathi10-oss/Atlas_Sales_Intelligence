import os
import re
import requests
import gradio as gr
from dotenv import load_dotenv

import backend
import rag
import report

load_dotenv()
WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")
EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")

state = {"df": None, "store": None, "html": None}


def load_files(sales_file, doc_file):
    msgs = []
    try:
        if sales_file is None:
            raise ValueError("Please upload a sales CSV or Excel file.")
        state["df"] = backend.load_sales(sales_file)
        ok, wrong = backend.check_revenue(state["df"])
        msgs.append(f"Sales data loaded: {len(state['df'])} records. "
                    f"Revenue check (quantity x unit price): "
                    f"{'passed' if ok else 'FAILED for ' + str(len(wrong)) + ' rows'}.")
    except Exception as e:
        msgs.append(f"Sales file error: {e}")
    try:
        if doc_file is None:
            raise ValueError("Please upload a product PDF or TXT file.")
        state["store"] = rag.build_store(doc_file)
        msgs.append("Product document loaded and indexed.")
    except Exception as e:
        msgs.append(f"Document error: {e}")
    return "\n".join(msgs)


SALES_WORDS = ["revenue", "sales", "average", "region", "month",
               "category", "total", "top product", "highest"]


def ask(question):
    question = (question or "").strip()
    if not question:
        return "Please type a question."
    q = question.lower()
    is_sales = any(w in q for w in SALES_WORDS) and not any(
        w in q for w in ["warranty", "return", "deliver", "refund", "battery"])
    try:
        if is_sales:
            if state["df"] is None:
                return "Please upload and load the sales file first."
            return sales_answer(q)
        if state["store"] is None:
            return "Please upload and load the product document first."
        return rag.answer(state["store"], question)
    except Exception as e:
        return f"Sorry, something went wrong: {e}"


def sales_answer(q):
    m = backend.analyse(state["df"])
    if "average" in q:
        return (f"Average revenue per sales record: INR "
                f"{m['avg_revenue_per_record']:,.2f} "
                f"(total INR {m['total_revenue']:,.2f} divided by "
                f"{m['record_count']} records).")
    if "region" in q:
        return f"Top region: {m['top_region'][0]} with INR {m['top_region'][1]:,.2f}."
    if "month" in q:
        return "Monthly revenue: " + "; ".join(
            f"{k}: INR {v:,.2f}" for k, v in m["monthly"].items())
    if "category" in q or "desk" in q or "accessor" in q:
        return "Revenue by category: " + "; ".join(
            f"{k}: INR {v:,.2f}" for k, v in m["by_category"].items())
    if "product" in q or "highest" in q:
        return f"Top product: {m['top_product'][0]} with INR {m['top_product'][1]:,.2f}."
    return f"Total sales revenue: INR {m['total_revenue']:,.2f}."


def make_report():
    try:
        if state["df"] is None:
            return "Please upload and load the sales file first.", ""
        state["html"] = report.build_report(state["df"])
        return "Report generated.", state["html"]
    except Exception as e:
        return f"Report error: {e}", ""


def send_email(recipient):
    recipient = (recipient or "").strip()
    if not EMAIL_RE.match(recipient):
        return "Invalid email address. Please enter a valid recipient."
    if not state["html"]:
        return "Generate the report first. An empty report cannot be sent."
    if not WEBHOOK_URL:
        return "N8N_WEBHOOK_URL is not set in the .env file."
    payload = {"recipient": recipient,
               "report_title": "Atlas Sales Report",
               "html_report": state["html"]}
    try:
        r = requests.post(WEBHOOK_URL, json=payload, timeout=30)
        if r.status_code == 200:
            return f"Report sent to {recipient}."
        return f"Email failed (n8n returned {r.status_code}): {r.text[:200]}"
    except requests.exceptions.ConnectionError:
        return "Could not reach n8n. Make sure the n8n workflow is running."
    except Exception as e:
        return f"Email failed: {e}"


with gr.Blocks(title="Atlas Sales Intelligence Assistant") as demo:
    gr.Markdown("# Atlas Sales Intelligence Assistant")
    with gr.Row():
        sales_in = gr.File(label="Sales data (CSV / Excel)",
                           file_types=[".csv", ".xlsx", ".xls"], type="filepath")
        doc_in = gr.File(label="Product document (PDF / TXT)",
                         file_types=[".pdf", ".txt"], type="filepath")
    load_btn = gr.Button("Load files")
    load_out = gr.Textbox(label="Status", lines=3)
    load_btn.click(load_files, [sales_in, doc_in], load_out)

    question = gr.Textbox(label="Ask a question")
    ask_btn = gr.Button("Ask")
    answer_out = gr.Textbox(label="Answer", lines=4)
    ask_btn.click(ask, question, answer_out)

    rep_btn = gr.Button("Generate Report")
    rep_status = gr.Textbox(label="Report status")
    rep_view = gr.HTML(label="Report preview")
    rep_btn.click(make_report, None, [rep_status, rep_view])

    email_in = gr.Textbox(label="Recipient email")
    send_btn = gr.Button("Send Email")
    send_out = gr.Textbox(label="Email status")
    send_btn.click(send_email, email_in, send_out)

if __name__ == "__main__":
    demo.launch()