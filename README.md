# Odoo RAG Sales Assistant

**A hybrid RAG-based conversational assistant for querying Odoo sales data.**

Odoo RAG Sales Assistant is an AI-powered chatbot designed to facilitate access to business information stored in Odoo. It allows users to ask questions in natural language and retrieve relevant sales information through an automated workflow.

The project combines **Streamlit**, **n8n**, **Odoo**, and **Llama 3.2 (via Ollama)** to build a conversational interface for querying structured business data.

## Project Overview

Traditional ERP interfaces often require users to navigate through multiple menus and reports to retrieve specific business information.

This project provides a conversational alternative: users ask questions in natural language, the system retrieves the relevant information from Odoo, processes the results, and generates a clear response.

### Main Features

- Natural language interaction through a Streamlit chatbot.
- Retrieval of structured sales data from Odoo.
- Automatic identification of user query intent.
- Sales revenue analysis.
- Retrieval of pending quotations.
- Consultation of confirmed sales orders.
- Identification of top customers.
- Identification of best-selling products.
- AI-assisted response generation in French.
- Basic consistency validation of generated numerical information.

## Architecture

The solution follows a hybrid RAG approach adapted to structured ERP data.

1. **User Interface:** Streamlit receives the user's question.
2. **Workflow Orchestration:** n8n receives the request through a webhook.
3. **Intent Detection:** A JavaScript node identifies the type of query.
4. **Data Retrieval:** n8n queries Odoo sales models, including `sale.order` and `sale.order.line`.
5. **Data Processing:** JavaScript nodes calculate and organize the retrieved information.
6. **Response Generation:** Llama 3.2 receives the retrieved business context and formulates a natural-language response.
7. **Validation:** A JavaScript node checks numerical consistency before returning the response.

The general-purpose conversation branch handles greetings and questions outside the supported sales queries without performing the same retrieval process.

## Technologies

| Technology | Role |
|---|---|
| Python | Application logic |
| Streamlit | Chatbot interface |
| n8n | Workflow orchestration |
| Odoo Online | ERP and business data source |
| Llama 3.2 | Language model |
| Ollama | Local LLM execution |
| JavaScript | Intent detection and data processing |
| Git / GitHub | Version control |

## Supported Queries

Examples of questions:

- What is the total confirmed sales revenue?
- How many quotations are currently pending?
- What are the confirmed orders this month?
- Who are the top five customers?
- What are the best-selling products?
- Hello, what can you do?

The results depend on the available Odoo data and the filters implemented in the workflow.

## Project Structure

```text
Odoo-RAG-Sales-Assistant/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── n8n/
│   └── odoo_bot.json
├── docs/
│   └── architecture.md
└── screenshots/
    ├── chatbot.png
    └── workflow.png
```

## Installation and Configuration

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/Odoo-RAG-Sales-Assistant.git
cd Odoo-RAG-Sales-Assistant
```

### 2. Create a Python environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure n8n

- Import `n8n/odoo_bot.json` into your n8n instance.
- Configure the required Odoo credentials.
- Configure the Ollama connection and Llama 3.2 model.
- Verify the Odoo models and fields used by the workflow.
- Activate the workflow and obtain the production webhook URL.

### 5. Configure the Streamlit application

Set the webhook URL in the application configuration. The application must point to the active n8n webhook endpoint.

Do not commit private webhook URLs, API keys, passwords, or other credentials.

### 6. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed by Streamlit.

## Requirements

The project requires:

- Python 3.10 or later.
- A running n8n instance.
- An accessible Odoo instance with the required sales data and API access.
- Ollama installed and running.
- The Llama 3.2 model available in Ollama.

The Odoo credentials and n8n connections must be configured separately by each user.

## RAG Approach

This project implements a **hybrid RAG approach over structured business data**.

Unlike document-oriented RAG systems that commonly use embeddings and vector databases, this implementation retrieves relevant information directly from Odoo through its structured business models.

The retrieved information is processed and injected into the language model's context before response generation.

**Note:** The current implementation does not rely on a vector database or semantic document retrieval. The general conversation branch also operates without the retrieval pipeline.

## Security Considerations

- Never commit Odoo credentials or API keys.
- Do not publish private webhook URLs.
- Remove sensitive workflow metadata before sharing the n8n export.
- Use environment variables or a secrets manager for private configuration.
- Use demonstration data when sharing screenshots.

## Limitations and Future Improvements

Potential improvements include:

- Replacing regular-expression intent detection with a more flexible classification mechanism.
- Improving validation of generated responses, including entity names and business figures.
- Adding conversational memory.
- Supporting additional Odoo business modules.
- Implementing more advanced retrieval and filtering mechanisms.
- Adding automated tests and improved error handling.

## Project Status

Developed as an AI and automation project to explore the integration of Retrieval-Augmented Generation (RAG), large language models, workflow orchestration, and ERP systems.

**Note:** The original demonstration used a temporary Odoo Online trial instance. Reproduction requires an accessible Odoo instance with compatible API access and configured credentials.

## Author

**Youssouf Moussa**


