# Lagune Market • local learning example

Ask questions in English or French, compare monthly delivery reports and open the source documents behind each answer. The Streamlit interface and Python backend run together on your computer. Ollama runs the language model locally.

![Lagune Market desktop interface](preview.png)

[Chat with sources](results/chat.png) · [Mobile view](results/mobile.png) · [Bilingual evaluation](results/answers.csv)

This is an AI-authored reference implementation for study. BuildersLab asks participants to write their own code and documentation. Do not submit this example as your own work.

[Original assignment and data](https://huggingface.co/datasets/BuildersLab/lagune-market-ecommerce/tree/main/ai-engineer) by BuildersLab, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original bilingual Markdown files and questions are included. Generated results are separate.

## Run on this PC

Open Ollama, then double-click Start Lagune.cmd if the local server is stopped. Visit http://127.0.0.1:8518. The first model response may take longer while Ollama loads its weights.

## Fresh Windows setup

Install Python and Ollama. From the project folder in PowerShell run

~~~powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
ollama pull qwen2.5:3b
.\Start Lagune.cmd
~~~

## Follow a question through the code

Start with `answer()` in assistant.py. Read it like a list of decisions. Each time you see a return, that path ends and the app displays the result.

| Function | What to look for |
| --- | --- |
| `load_docs()` | Each file gets a number from its filename. The program keeps both the name and the text. |
| `is_private()` | A request for a customer’s phone number stops here, before Ollama sees it. |
| `select_docs()` | The question determines which document numbers to use. No match means the assistant says it doesn’t know. |
| `get_evidence()` | A loop collects the relevant text from each selected document. |
| `ask_model()` | Ollama receives the question and the selected text. |

Ask “How long is the warranty on a tablet?”

1. In app.py, the chat input saves your question. The app calls answer in assistant.py.
2. The program detects English and checks for sensitive requests. The interface language is the fallback for an ambiguous question.
3. In retrieval.py the word warranty selects document 8. Look in docs/en/08-warranty.md. Tablets have six months of coverage. Other electronics get three.
4. In assistant.py, ask_model sends the question and relevant text to Qwen on this computer. The local API returns a message. The program attaches the filename from the document it actually read.
5. In app.py, display shows the answer and an expandable copy of that file. Check the number yourself.

Try “Did on-time deliveries go up or down from May to June?” Both reports are selected. Python extracts 70.7 and 61.9 and calculates the 8.8 percentage point drop. Price thresholds also use Python. These calculations avoid known model errors.

Try “Do we offer gift wrapping?” No matching policy means unknown. A seller requesting a customer phone number triggers a refusal based on document 10. Neither needs a model call.

## Verification

With Ollama running, regenerate the CSV and run the offline checks. Regeneration overwrites results/answers.csv. The browser check also needs the running app, Edge and Playwright.

~~~powershell
.\.venv\Scripts\python evaluate.py
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python -m pip install playwright
.\.venv\Scripts\python check_ui.py
~~~

The CSV lists the configured model for the run. Rule-based answers bypass it. Automated checks cover expected file IDs, detected language, response type and selected facts. Read the full replies against the cited sources too.

## Limits

Ask one self-contained question at a time. Chat history is displayed during the session but never sent back to the model. Matching relies on topic words and the structure of these particular documents. Unfamiliar wording, different months, compound questions or unsupported assumptions can lead to misses or misleading replies. Privacy checks are illustrative. Use only fictional data. This is a local trial, with no public hosting, user accounts or production security guarantees.
