# Agentic Bug Hunter (MCP + Groq)

## Overview
Agentic Bug Hunter predicts the most likely buggy line in C++ API usage code and generates an explanation with a fix suggestion.

The system works even when the correct code is not available.

## Features

- Bug localization using LLM
- Retrieval-Augmented Generation using MCP server
- Explanation + fix suggestion
- CSV input/output pipeline
- Designed for hidden test datasets

## Project Architecture

AGENTIC_BUG_HUNTER
│
├── code/
│   ├── agents/
│   │   ├── explanation_agent.py
│   │   ├── groq_localizer_agent.py
│   │   ├── mcp_agent.py
│   │   ├── parser_agent.py
│   │   └── writer_agent.py
│   │
│   ├── utils/
│   │   ├── io_utils.py
│   │   ├── query_utils.py
│   │   ├── text_utils.py
│   │   └── evaluate.py
│   │
│   ├── server/
│   │   ├── embedding_model/
│   │   ├── storage/
│   │   └── mcp_server.py
│   │
│   ├── data/
│   │   └── sample.csv
│   │
│   ├── main.py
│   └── test_mcp.py
│
├── output/
│   └── output.csv
│
├── requirements.txt
├── README.md

## Installation

pip install -r requirements.txt

## Run Project

cd code
python main.py

## Output

The system generates:

output/output.csv