# Atlas Sales Intelligence Assistant

An AI-powered sales assistant for Northstar Systems (fictional). It answers product and policy questions from a PDF using RAG, calculates sales metrics with pandas, generates a fixed-format HTML report, and emails it through an n8n workflow.

## 15-Minute Video Explanation

https://drive.google.com/file/d/1eR7Z4AxOIgqQT6gqIILnq6FGzE83R9xE/view?usp=sharing

## Business Problem

Sales managers need fast answers to product questions (warranty, returns, delivery) and reliable sales figures (revenue, top product, top region), plus a standard report they can send to stakeholders.

## Architecture

- **Gradio** web app (`app.py`): file upload, question box, report generation, email sending
- **pandas** (`backend.py`): validates the sales file and calculates all metrics
- **RAG** (`rag.py`): PDF text extraction, chunking, embeddings, Chroma vector store, retrieval, LLM answer
- **HTML report** (`report.py`): fixed-format performance report
- **n8n workflow**: Webhook -> IF validation -> Send Email, with an error path

## Tech Stack

Python, pandas, Gradio, LangChain, Chroma, Google Gemini (see note below), n8n, SMTP.

> **Note on the LLM:** the brief specifies DeepSeek. Because of API cost, this project uses a Google Gemini model through LangChain instead. Only the model name and key in `.env` and the LLM call in `rag.py` are model-specific.

## Setup

1. Clone the repository and open the folder.
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in your own values (never commit `.env`):
   ```
   GEMINI_API_KEY=your_key
   GEMINI_MODEL=gemini-helium
   N8N_WEBHOOK_URL=http://localhost:5678/webhook/atlas-sales-report
   ```
5. Run the app: `python app.py`, then open http://127.0.0.1:7860

## Run the n8n Workflow

1. Run `npx n8n` and open http://localhost:5678.
2. Create a workflow with these nodes:
   - **Webhook**: POST, path `atlas-sales-report`, Respond = "Using 'Respond to Webhook' Node"
   - **Validate Request** (If): `{{ $json.body.recipient }}` matches regex `^[\w.+-]+@[\w-]+\.[\w.-]+$` AND `{{ $json.body.html_report }}` is not empty
   - **Send Report Email** (true branch): SMTP credential (Gmail app password, host `smtp.gmail.com`, port 465, SSL on); To `{{ $json.body.recipient }}`; Subject `{{ $json.body.report_title }}`; Format HTML; HTML `{{ $json.body.html_report }}`
   - **Respond Success**: JSON `{"status":"success","message":"Report sent"}`, code 200
   - **Respond Error** (false branch): JSON `{"status":"error","message":"Invalid recipient email or empty report"}`, code 400
3. Publish the workflow so the production URL works.

## How to Use

1. Upload `sample_data/sales_data.csv` and `sample_data/product_information.pdf`, click **Load files**.
2. Ask questions, click **Generate Report**, enter a recipient, click **Send Email**.

## Example Questions

- What is total sales revenue? (INR 227,300.00)
- Which product generated the highest revenue? (Bluetooth Keyboard)
- Which region generated the most revenue? (South)
- What is the average revenue per record? (INR 2,705.95)
- Compare monthly sales revenue.
- What is the warranty period for the Bluetooth Keyboard? (12 months)
- What is the exact battery capacity of the Bluetooth Keyboard? (not available in the document)

## Error Handling

Invalid email, empty report, missing or invalid sales data, unreadable files, unknown document information, and unreachable n8n all show a clear message instead of crashing.

## Screenshots

See the PNG files 01 to 08 in the repository root.

## Known Limitations

- Question routing uses keyword matching, so unusual phrasing may route to the wrong component.
- The report is fixed-format by design.
- n8n runs locally, so it must be running for email to work.
- Model names change over time; update `GEMINI_MODEL` if a model is retired.
