# FINZO — 5-Minute Backend & System Architecture Presentation Script

> **Tone**: Confident, professional, clear, and natural engineering explanation.  
> **Target Time**: 4.5 to 5.0 Minutes.

---

### [0:00 – 0:45] Introduction & The Problem We Solved
"Good morning respected professors and panel members. Today, I am presenting the backend and system architecture for **Finzo — our AI-Powered Banking Cross-Selling & Personalized Marketing Platform**.

In traditional retail banking, cross-selling is inefficient and spam-heavy. Every customer receives the exact same credit card email or loan SMS regardless of their financial needs. Finzo solves this by creating an end-to-end intelligent pipeline that connects **Machine Learning**, **Generative AI**, and **Enterprise Communication Gateways** to ensure the **Right Customer** gets the **Right Product**, over the **Right Channel**, with a **Tailored Message**."

---

### [0:45 – 1:30] Backend & Database Architecture
"As the backend engineer, I designed our server using **FastAPI** on an asynchronous ASGI runtime, following a clean **3-Tier Layered Architecture** with strict separation between **Routers**, **Services**, and **Repositories**.

For data persistence, we utilized **SQLAlchemy 2.0 ORM** across 5 core relational models: `customer_360`, `products`, `recommendations`, `campaign_history`, and `delivery_records`. 

In our development prototype, the backend connects to SQLite for portable local execution. For enterprise production, our architecture is fully mapped to **PostgreSQL 15+** with connection pooling and ACID transactional safety, enabling seamless migration without modifying business code."

---

### [1:30 – 2:30] ML & GenAI Integration
"A key architectural principle in Finzo is **Separation of Concerns between Decisioning and Copywriting**.

1. **Machine Learning Layer**:
   - We segment customers into 8 behavioral clusters using **K-Means**.
   - We evaluate product propensity using specialized models: **XGBoost** for credit cards, **LightGBM** for fixed deposits, **CatBoost** for personal and auto loans, and **Random Forest** for investments.
   - Our **Channel Engine** deterministically decides the optimal delivery channel: Email vs AI Voice.
   - The backend ingests these pre-trained models via our `MLAdapter` without retraining during live requests.

2. **Generative AI Layer**:
   - We integrate **Google Gemini** (`gemini-3.5-flash-lite`) strictly for language personalization.
   - We enforce **Channel Immutability**: GenAI is never allowed to override the ML-recommended product or channel.
   - Programmatic **guardrails** validate all generated copy to prevent hallucinations and unapproved financial claims."

---

### [2:30 – 3:30] Communication Gateways & Real-World Engineering
"Once a marketing campaign is generated, it goes through a **Human-in-the-Loop Approval Gate** where the banker can review, edit, approve, or reject the draft.

When dispatched:
- **For Email**: We integrate **SendGrid’s v3 Mail Send API**. To resolve the common issue where Gmail blocks external CDN product images, we implemented an **Inline CID Attachment Pipeline**. High-res product PNGs (`P001.png`–`P010.png`) are read from disk, encoded as Base64 MIME multipart attachments, and referenced with `cid:finzo-product-Pxxx`—ensuring 100% reliable image rendering in Gmail.
- **For Outbound Voice**: We integrate **Dograh Conversational AI** connected with **Vobiz telephony**. The backend packages dynamic `initial_context`—including customer name, talking points, objection handling, and optimal call times—allowing the AI Voice Agent to conduct personalized, natural phone conversations."

---

### [3:30 – 4:30] End-to-End Walkthrough Example
"To give a concrete example:
- Consider demo customer **C18859**, a salaried professional in Delhi.
- The K-Means model categorizes him into **Segment 2 (High Recency)**.
- XGBoost computes an **88% propensity for Product P001 (Everyday Credit Card)**.
- The Channel Engine selects **Email**.
- Gemini generates tailored copy emphasizing grocery cashback and digital card perks.
- `ProductAssetService` resolves `P001` and attaches `P001.png` with `cid:finzo-product-P001`.
- The banker approves the campaign, and SendGrid delivers the email with a 202 Accepted status."

---

### [4:30 – 5:00] Quality Assurance & Conclusion
"Finally, system reliability and code quality are backed by **132 automated tests** in `pytest` covering API contracts, ML inference validation, GenAI guardrails, and SendGrid/Dograh payload integrity—all passing with 100% success.

In summary, Finzo is not a simple CRUD wrapper; it is an intelligent, high-performance banking orchestration platform. Thank you, and I look forward to your questions."
