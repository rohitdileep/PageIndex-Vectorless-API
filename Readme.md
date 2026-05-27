# Vectorless RAG Chatbot

A production-ready Vectorless Retrieval-Augmented Generation (RAG) chatbot built using:

- FastAPI
- OpenAI GPT-4o-mini
- PageIndex
- PostgreSQL
- SQLAlchemy
- Async LRU Cache

This project avoids vector databases and cosine similarity search by using PageIndex document tree retrieval.

---

# Features

- Vectorless retrieval using PageIndex
- FastAPI REST API
- PostgreSQL chat history storage
- Session-based conversations
- Async OpenAI integration
- LRU caching for cost optimization
- Logging support
- Chat history retrieval
- Session ID update
- Clear chat endpoint

---

# Tech Stack

- Python
- FastAPI
- OpenAI API
- PageIndex
- PostgreSQL
- SQLAlchemy
- Async LRU



# For running API 
uvicorn main:app --reload --reload-exclude "*.log"

        # For ex:
                {
               "user_question": "Any general information mentioned for people with disabilities ? ",
              "session_id": "003"
}

        ## Generated Answer:
                {
                    "003": "003",
                    "answer": "Pierpont Community & Technical College is committed to complying with the Americans with Disabilities Act (ADA) and other relevant legislation to ensure equal employment opportunities for individuals with disabilities. The college prohibits discrimination based on disability in all employment practices and will provide reasonable accommodations for qualified applicants and employees, unless it causes undue hardship. Employees needing accommodations should contact Human Resources to discuss their needs. The policy outlines definitions of disability, major life activities, reasonable accommodations, and the process for requesting accommodations."
                    }