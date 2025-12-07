# Personal Projects

---

## Project: IV-AI — Document-to-Model Training Pipeline

- **Timeline**: Oct 2024 → Oct 2025
- **Tags**: AI, LLM, Fine-tuning, Data Pipeline, Python, MLOps
- **Link**: N/A

### Overview

Built an end-to-end, production-oriented pipeline to convert raw documents into validated instruction-tuning datasets and fine-tune language models with minimal GPU resources. The pipeline covers extraction, OCR fallback, chunking, embedding and retrieval, automated annotation using a local Ollama model, validation/export to SFT JSONL, and efficient fine-tuning with LoRA adapters and QLoRA (4-bit quantization).

### Key Contributions

- Architected the full pipeline: design, implementation, testing and documentation.
- Implemented text extraction (PyMuPDF), DOCX parsing (python-docx), and OCR fallback (Tesseract via pytesseract).
- Built robust chunking logic (overlap, provenance metadata, page offsets) and exported chunk artifacts for QA and retrieval.
- Integrated local Ollama model for automated annotation (Q&A, summaries, grounding checks) and designed prompt templates for consistent outputs.
- Implemented validation and export tooling to convert annotated outputs into SFT JSONL (instruction/response format) for training.
- Integrated training flow using Hugging Face Transformers + accelerate and PEFT (LoRA). Used QLoRA and bitsandbytes to enable 4-bit quantized training.
- Wrote adapter utilities to merge LoRA weights back into base models, and provided guidance for GGUF export and Ollama deployment.
- Standardized model IDs and runtime configuration across the repo and created E2E test reports and READMEs to ensure reproducibility.

### Technologies Used

- Python
- PyMuPDF, python-docx
- Tesseract, pytesseract, Pillow
- Hugging Face Transformers, Accelerate, PEFT (LoRA), QLoRA, bitsandbytes
- sentence-transformers
- hnswlib, FAISS
- Ollama
- GGUF

### Lessons Learned

- LoRA + QLoRA is a practical sweet spot for on-prem / consumer-GPU fine-tuning, but requires careful numerical handling and validation after quantization.
- Automated annotation accelerates dataset creation, but quality filtering and grounding checks are essential to avoid amplifying hallucinations.
- Retrieval (RAG) is often more robust than trying to memorize facts via SFT when you need up-to-date or long-tail facts.
- Investing in reproducible configs, dry-run modes and small E2E tests saves time during iteration and debugging.

---
