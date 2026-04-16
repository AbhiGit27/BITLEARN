# BITlearn

BITlearn is an AI-powered academic assistant that helps students understand Computer Science subjects using Retrieval-Augmented Generation (RAG).

It retrieves explanations directly from textbooks for:
- Operating Systems (OS)
- Computer Organization & Architecture (COA)
- Programming for Problem Solving (PPS)

The system ensures explanations are grounded in real course material and reduces hallucinations using similarity scoring.

---

## Features

- RAG-based textbook search
- Subject filtering (OS, COA, PPS)
- Beginner → Advanced explanation levels
- Multi-language explanations
- Page-level textbook references
- Hallucination confidence indicator
- Relevant YouTube video suggestions
- Page preview viewer

---

## Tech Stack

- Python
- Streamlit
- ChromaDB (Vector Database)
- Sentence Transformers
- Google Gemini API
- PyMuPDF
- NumPy

---
How it works
User asks a question
Query is expanded for abbreviations (e.g. FCFS → First Come First Serve)
Relevant textbook chunks are retrieved using embeddings
Gemini generates explanation grounded in textbook context
Hallucination score checks similarity between answer and source
UI shows:
explanation
textbook page reference
relevant YouTube videos


Textbooks and generated ChromaDB are NOT uploaded to GitHub because:

file sizes exceed 100MB
database can be regenerated locally
keeps repository lightweight
