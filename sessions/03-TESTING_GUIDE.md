# Session 03: Documents and RAG Bot - Complete Testing Guide

## Overview
This guide walks you through end-to-end testing of the document upload, indexing, and RAG bot query pipeline. By the end, you'll have a working knowledge base searchable through text and voice queries.

---

## Phase 1: Database Setup

### Step 1.1: Apply Database Migration
Before anything else, apply the Session 3 database migration to create the necessary tables.

**Option A: Via Supabase Dashboard**
1. Go to [Supabase Dashboard](https://app.supabase.com) → Select your project
2. Click **SQL Editor** → **New Query**
3. Copy the entire contents of `backend/db/02_session_3_documents.sql`
4. Paste into the editor and click **Run**
5. Verify success: You should see no errors and tables created

**Option B: Via Supabase CLI** (if installed)
```bash
supabase db push
```

**What this creates:**
- `documents` table: Store uploaded files and their processing status
- `embeddings` table: Store text chunks and their vector embeddings
- `bot_interactions` table: Log every query, response, and user feedback
- `analytics_events` table: Track document uploads, queries, escalations
- Storage bucket: `documents` bucket for file storage

### Step 1.2: Verify Tables
In Supabase Dashboard → **Table Editor**, confirm these tables exist:
- ✅ `documents` (status: queued, extracting, chunking, indexing, indexed, failed)
- ✅ `embeddings` (with vector(1536) column)
- ✅ `bot_interactions` (with helpful, escalated, asked_secretary fields)
- ✅ `analytics_events`

---

## Phase 2: Backend Verification

### Step 2.1: Start Backend Server
```bash
cd backend
source venv/Scripts/activate  # or: venv\Scripts\activate (Windows)
python main.py
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 2.2: Health Check
Test the backend is alive:

**Using curl:**
```bash
curl http://localhost:8000/api/health
```

**Expected response:**
```json
{
  "status": "ok",
  "version": "2.1.0"
}
```

### Step 2.3: Database Connection Test
```bash
curl http://localhost:8000/api/health/db
```

**Expected response:**
```json
{
  "status": "connected",
  "message": "Supabase database is reachable"
}
```

### Step 2.4: Verify Document Endpoints
Test the document API endpoints exist and respond:

```bash
# List documents for a society (will be empty)
curl -X GET "http://localhost:8000/api/documents?society_id=<YOUR_SOCIETY_ID>" \
  -H "Authorization: Bearer <YOUR_TOKEN>"

# Expected: {"documents": []}
```

---

## Phase 3: Frontend - Secretary Document Upload Flow

### Prerequisites
- Resident app running (see Phase 4.1)
- Secretary account created and approved
- Logged in as secretary

### Step 3.1: Start Resident App
```bash
cd resident-app
npx expo start --clear
```

Press `w` for web or scan QR code for mobile.

### Step 3.2: Secretary Login
1. Phone: `+919876543210`
2. Tap "Test Mode" (if AUTH_BYPASS_OTP=true in .env)
3. Verify OTP screen
4. Select "secretary" role in mock context (or use real secretary account)
5. Should land on **SecretaryDashboard**

### Step 3.3: Navigate to Documents Tab
1. From SecretaryDashboard, tap the **Documents** tab
2. Should see: "No documents yet" empty state
3. Tap **Upload** button

### Step 3.4: Upload a Test Document
1. Tap **Upload** button
2. File picker opens → select a PDF or DOCX:
   - For PDF: [Download sample bye-laws PDF](https://example.com/sample.pdf)
   - For DOCX: Create a simple Word doc with society rules
   - Or use any text-heavy PDF
3. Enter title: e.g., "Society Bye-Laws 2024"
4. Tap **Upload**

### Step 3.5: Monitor Processing Status
After upload, document should transition through states:

```
queued → extracting → chunking → indexing → indexed
```

Watch the status pill in the documents list:
- Yellow "Queued" → Blue "Extracting" → Blue "Chunking" → Blue "Indexing" → Green "Indexed"

**What's happening:**
- `extracting`: PDF/DOCX text extraction via PyPDF2/python-docx
- `chunking`: Text split into 160-word overlapping chunks
- `indexing`: Embeddings generated via OpenAI text-embedding-3-small
- Chunks stored in pgvector with cosine similarity index

**Duration:** 5–30 seconds depending on document size

### Step 3.6: Verify Indexed Status
1. When status becomes **Indexed**, tap on the document row
2. Details panel shows:
   - ✅ Chunks: (should be > 0, e.g., "47 chunks")
   - ✅ Status: "indexed"
   - ✅ Step: "indexed"
3. Metrics banner should update:
   - "1 indexed · 0 processing · 0 failed"

### Step 3.7: Test Reindex
1. Tap **Reindex** button on the details panel
2. Status should revert to "queued" → "indexing" → "indexed"
3. Verify chunk count doesn't change (or increases if document was truncated)

### Step 3.8: Test Delete
1. Tap **Delete** button
2. Confirm in alert
3. Document removed from list
4. Metrics update: "0 indexed"

### Step 3.9: Upload Another Document for Testing
Repeat Step 3.4 with a different file (e.g., "Maintenance Charges Schedule.pdf")
- We'll query against this in Phase 4

**Checkpoint:** You now have at least one indexed document ready for resident queries.

---

## Phase 4: Frontend - Resident Ask Bot Flow

### Step 4.1: Switch to Resident Account
1. Logout from secretary account
2. Login with a different resident phone: `+919876543211`
3. Select "resident" role
4. Join the same society using society code
5. Wait for approval (or auto-approve if secretary)
6. Land on **HomeScreen**

### Step 4.2: Verify Bot Card Visible
1. On HomeScreen, scroll to see **"Ask about your society"** card
2. Shows: "Can I keep a pet? Visitor parking?"
3. Tap the card or **Ask** button in bottom nav

### Step 4.3: Test Text Query
1. Navigate to **AskBotScreen**
2. You should see welcome message:
   - "Namaste Priya! Ask me anything about your society..."
3. Type a question related to your uploaded document:
   - If you uploaded bye-laws: "What is the pet policy?"
   - If you uploaded maintenance: "What are the maintenance charges?"
   - Or: "What is the visitor parking policy?"
4. Tap **Send**

### Step 4.4: Verify Bot Response
The response should include:

1. **Answer text** (generated from indexed chunks):
   - Format: "Based on [Document Title] ([Section]), [answer excerpt]"
   - Example: "Based on Society Bye-Laws 2024 (Section 5), Pets are allowed only with prior approval from the managing committee."

2. **Source citation** (📄 source):
   - Document title (e.g., "Society Bye-Laws 2024")
   - Section reference (e.g., "Section 5" or "Chunk 12")
   - Tap to see the full excerpt

3. **Suggestions** (follow-up prompts):
   - Three suggested next questions (extracted from chunks)
   - Tap any suggestion to auto-fill the input box

4. **Feedback actions**:
   - 👍 **Helpful**: Mark answer as correct
   - 👎 **Not really**: Mark as unhelpful
   - 💬 **Ask Secretary**: Escalate to secretary for manual review

### Step 4.5: Test Helpful/Unhelpful Feedback
1. Tap 👍 **Helpful** on a bot response
2. Button state changes (or shows confirmation)
3. Check backend logs: Should see event `bot_feedback_given` with helpful=true

### Step 4.6: Test Ask Secretary Escalation
1. On a bot response, tap 💬 **Ask Secretary**
2. Alert: "Your question has been sent to the secretary"
3. Backend creates escalation record in `bot_interactions` with escalated=true
4. Secretary sees this in their escalations dashboard (Phase 5)

### Step 4.7: Test Suggestion Tap
1. Tap one of the suggested follow-up questions
2. Text should auto-fill the input box
3. Send the new query
4. Bot should return a related answer

### Step 4.8: Test No Documents Scenario
1. Logout and create a new society without uploading documents
2. Try to ask a question
3. Bot should respond:
   - "I could not find a matching document passage for that question yet. I have sent it to the secretary for review."
   - Confidence: 0.0 (no documents to match against)
   - Auto-escalated to secretary

**Checkpoint:** Text queries are working with citations and escalation.

---

## Phase 5: Test Voice Query Flow

### Step 5.1: Navigate to Voice Query
1. From AskBotScreen, look for a **🎤 Voice button** or nav item
2. Or navigate via: HomeScreen → AskBot card → 🎤 button
3. Should land on **VoiceQueryScreen**

### Step 5.2: Record Voice Input
1. Screen shows: "Ready to listen..."
2. Tap **Record** button
3. Speak a question: "Can I keep dogs in my flat?"
4. Tap **Stop** button
5. Transcript should appear: e.g., "Can I keep dogs in my flat?"

### Step 5.3: Submit Voice Query
1. Tap **Send** to submit the transcript
2. Backend calls `/api/bot/voice-query` with transcript
3. RAG pipeline runs same as text query
4. Response displayed with sources and suggestions

### Step 5.4: Verify Query Type
1. In `bot_interactions` table, check the `query_type` column
2. Should be "voice" for voice queries, "text" for text queries

---

## Phase 6: Backend Query Tracing

### Step 6.1: Check bot_interactions Table
Via Supabase Dashboard → **Table Editor** → `bot_interactions`:

For each query, you should see:
- ✅ `query_text`: Your original question
- ✅ `response_text`: Full bot answer
- ✅ `confidence`: 0.0–0.99 (how confident the answer is)
- ✅ `response_time_ms`: How long the query took (e.g., 234 ms)
- ✅ `sources`: JSON array of cited documents and chunks
- ✅ `suggestions`: JSON array of follow-up questions
- ✅ `helpful`: null (until feedback) → true/false (after feedback)
- ✅ `escalated`: true if confidence < 0.18 or user tapped "Ask Secretary"
- ✅ `created_at`: Timestamp of query

### Step 6.2: Check embeddings Table
Via Supabase Dashboard → `embeddings` table:

- ✅ Rows should exist for each chunk of each document
- ✅ `chunk_text`: The 160-word text chunk
- ✅ `embedding`: Vector(1536) of the chunk's embedding
- ✅ `society_id`: Foreign key to the society
- ✅ `document_id`: Foreign key to the document
- ✅ `section_ref`: e.g., "Section 2" or "Chunk 5"

### Step 6.3: Check analytics_events Table
Via Supabase Dashboard → `analytics_events` table:

Should see events like:
- `document_uploaded`: When secretary uploads a file
- `document_indexed`: When indexing completes
- `bot_query_started`: When resident starts a query
- `bot_query_completed`: When response is generated
- `bot_escalated`: When answer is escalated
- `bot_feedback_given`: When resident taps helpful/unhelpful

---

## Phase 7: Edge Cases and Error Scenarios

### Step 7.1: Test Low Confidence Handling
1. Upload a bye-laws PDF
2. Ask a completely unrelated question: "What is the weather today?"
3. Expected behavior:
   - Bot returns "I could not find..." message
   - Automatically escalated to secretary (escalated=true)
   - Secretary sees this in escalations queue

### Step 7.2: Test Large Document Processing
1. Upload a large PDF (10+ MB or 100+ pages)
2. Monitor processing time
3. Verify chunks are created correctly
4. Query should still work (though may take longer)

### Step 7.3: Test Multiple Documents
1. Upload 3–5 documents (bye-laws, minutes, notices, etc.)
2. Ask a question that could match multiple documents
3. Verify bot picks the highest-scoring chunk
4. Sources should show which document it came from

### Step 7.4: Test Document Deletion During Processing
1. Start uploading a large document
2. Before it finishes indexing, tap **Delete**
3. Verify: Document removed, chunks cleaned up
4. No orphaned embeddings

### Step 7.5: Test Invalid File Formats
1. Try uploading a `.txt` file (should work, treated as text)
2. Try uploading a `.jpg` file (should fail or be handled gracefully)
3. Verify error message: "Unsupported file type"

---

## Phase 8: Performance and Logging

### Step 8.1: Monitor API Latency
Check `bot_interactions.response_time_ms` for typical values:
- **Optimal:** 100–500 ms
- **Acceptable:** 500–2000 ms
- **Slow:** > 2000 ms (indicates embedding generation or network bottleneck)

### Step 8.2: Check Embedding Generation
Verify OpenAI API is being called:

In backend logs, you should see requests to OpenAI:
```
POST https://api.openai.com/v1/embeddings
Model: text-embedding-3-small
Tokens used: ~100–500 per chunk
```

### Step 8.3: Verify RLS Policies
Each resident should only see:
- Documents from their own society
- Bot interactions from their own society

Test by:
1. Create two different societies
2. Login as resident in Society A
3. Try to query: `GET /api/documents?society_id=SOCIETY_B_ID`
4. Should return empty or 403 Forbidden

---

## Phase 9: Secretary Escalations Dashboard

### Step 9.1: Create Escalations
1. As resident, ask bot several questions with low confidence
2. Or tap "Ask Secretary" manually
3. Each escalation is logged with:
   - Original query
   - Bot's attempt at an answer
   - Why it was escalated (low confidence or user request)

### Step 9.2: Secretary Reviews Escalations
As secretary:
1. Tap **Escalations** or **Pending** tab in SecretaryDashboard
2. See list of escalated queries
3. Each shows:
   - Resident's question
   - Bot's response
   - Confidence score
   - Escalation reason

### Step 9.3: Secretary Responds
Secretary can:
- ✅ Mark as resolved
- ✅ Add a manual answer
- ✅ Re-upload a more relevant document
- ✅ Dismiss the escalation

---

## Phase 10: Full End-to-End Test Scenario

**Scenario:** A new society joins Panchayat, uploads bye-laws, and residents start asking questions.

### Timeline:

1. **Day 1 - Secretary Setup** (15 min)
   - Secretary creates society with code (e.g., "PALM42")
   - Secretary logs in and uploads:
     - Bye-Laws 2024.pdf (50 pages)
     - Maintenance Charges Schedule.docx (5 pages)
     - Approved Vendors List.pdf (10 pages)
   - All documents indexed (check metrics: "3 indexed, 0 failed")

2. **Day 2 - Residents Ask Questions** (30 min)
   - 5 residents join society and approve (secretary approves join requests)
   - Resident 1 asks: "What is the pet policy?"
     - ✅ Gets answer from Bye-Laws with citation
     - ✅ Marks as helpful
   - Resident 2 asks: "What's the maintenance charge?"
     - ✅ Gets answer from Maintenance Charges Schedule
     - ✅ Asks for clarification via "Ask Secretary"
   - Resident 3 asks: "Can I paint my wall?"
     - ❌ No matching answer found
     - ✅ Escalated automatically due to low confidence
   - Resident 4 uses voice: "Who are the approved plumbers?"
     - ✅ Gets answer from Approved Vendors List
   - Resident 5 asks: "What is the weather?"
     - ❌ Unrelated question
     - ✅ Escalated and sent to secretary

3. **Day 3 - Secretary Reviews** (10 min)
   - Secretary opens escalations dashboard
   - Sees 3 escalated queries:
     - "Can I paint my wall?" (no documents match)
     - "What is the weather?" (out of scope)
     - Resident 2's clarification request
   - Secretary manually clarifies the maintenance charge query
   - Secretary uploads "Wall Painting Guidelines.pdf" for future reference
   - New document indexed (metrics: "4 indexed")

4. **Day 4 - Repeat Query Now Works** (5 min)
   - New resident joins, asks: "Can I paint my wall?"
   - ✅ Now matches the uploaded guideline
   - ✅ Bot provides citation from "Wall Painting Guidelines.pdf"
   - Marked as helpful
   - Escalation loop closes

---

## Phase 11: Success Criteria Checklist

At the end of testing, verify all criteria are met:

- ✅ At least one uploaded society document is indexed and queryable
- ✅ Bot answers include a source citation (document title + section)
- ✅ Text queries return accurate, cited answers
- ✅ Voice queries reach the same RAG pipeline and produce answers
- ✅ All queries and feedback are logged in `bot_interactions`
- ✅ Low-confidence answers are automatically escalated to secretary
- ✅ Residents can manually escalate via "Ask Secretary" button
- ✅ Secretary can see document processing status in real-time
- ✅ Secretary can upload, reindex, and delete documents
- ✅ Multiple documents are retrievable; bot picks the highest-scoring match
- ✅ Embeddings are stored and searchable via pgvector
- ✅ Performance is acceptable (queries < 2 seconds)

---

## Troubleshooting

### Backend Issues

**Problem:** Backend fails to start
- Check `.env` has `SUPABASE_URL`, `SUPABASE_KEY`, `OPENAI_API_KEY`
- Verify `AUTH_BYPASS_OTP=true` for testing
- Run: `python -m pytest` to check imports

**Problem:** Document upload fails
- Verify `documents` table exists in Supabase
- Check file size (should be < 50 MB)
- See backend logs for extraction errors

**Problem:** Bot queries return "no documents"
- Verify embeddings table has rows: `SELECT COUNT(*) FROM embeddings`
- Check `documents.status = 'indexed'`
- Ensure `society_id` in query matches uploaded document's `society_id`

### Frontend Issues

**Problem:** Upload button doesn't open file picker
- Verify `expo-document-picker` is installed: `npx expo doctor`
- On Android emulator, check file manager permissions

**Problem:** Bot response takes > 5 seconds
- Check backend logs for OpenAI API latency
- Verify network connectivity to `api.openai.com`
- Consider caching common queries

**Problem:** Sources not showing in response
- Verify `bot_interactions.sources` JSONB is being populated
- Check RAG function `rank_chunks()` is returning results
- Ensure at least 4 chunks matched the query

---

## Cleanup (Optional)

To reset for re-testing:

**Via Supabase SQL:**
```sql
DELETE FROM embeddings;
DELETE FROM documents;
DELETE FROM bot_interactions;
DELETE FROM analytics_events;
```

Then repeat from Phase 3.

---

## Next Steps

Once Session 3 testing is complete and working:
- Session 4 (Notice Board): Add announcement system with push notifications
- Session 5 (Complaints & Routing): Implement work order system with contractor assignment
- Session 6 (Vendors & Events): Add marketplace and calendar integrations

---

**Happy testing! 🚀**
