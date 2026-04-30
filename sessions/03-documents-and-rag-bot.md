# Session 03: Documents and RAG Bot

## Goal
Turn uploaded society documents into a searchable knowledge base and expose it through a cited chat and voice experience across the mobile resident app and the secretary web admin shell.

## Backend tasks
- Implement document upload endpoint and storage wiring.
- Implement document processing pipeline:
  - extract text from PDF and DOCX
  - clean text
  - chunk text
  - generate embeddings
  - store chunks in pgvector
  - mark document indexed or failed
- Implement query pipeline with retrieval, response generation, and citations.
- Implement voice query flow through transcription to the same bot pipeline.
- Log every interaction with response timing and helpfulness feedback.
- Add secretary escalation when the bot is uncertain or when the resident taps ask secretary.
- Keep answer scope locked to one society's uploaded documents.
- Add any shared schema / response types needed by both mobile and web clients.

## API endpoints
- POST /api/documents
- GET /api/documents
- GET /api/documents/{id}/status
- DELETE /api/documents/{id}
- POST /api/documents/{id}/reindex
- POST /api/bot/query
- POST /api/bot/voice-query
- PATCH /api/bot/interactions/{id}
- GET /api/bot/history
- GET /api/bot/escalations
- GET /api/documents/{id}/status should be wired into the secretary document screen state refresh loop

## Database tables
- documents
- embeddings
- bot_interactions
- analytics_events for query tracking if you mirror major actions into the event stream
- storage metadata or processing queue records if the implementation needs them

## Frontend tasks
### Secretary app / web
- Documents list screen in the admin web shell.
- Upload document screen.
- Document processing status screen.
- Reindex action and error state.
- Document detail drawer or page with index status and chunk count.

### Resident app
- Ask bot home entry point.
- Chat screen.
- Voice recording screen.
- Response screen with source citations.
- Helpful / not helpful action.
- Ask secretary action.

## Screen-by-screen work items
### Secretary screens
- Document library: title, file type, index status, chunk count, upload date.
- Upload modal: drag/drop or picker, progress indicator, success toast.
- Processing details: queued, extracting, chunking, indexing, failed, indexed.
- Empty states for societies with no uploaded documents yet.

### Resident screens
- Ask screen: prompt input, voice button, suggested prompts.
- Bot answer card: plain-language answer, source doc name, section reference, confidence note.
- Escalation state: confirms the question was sent to the secretary.
- Helpful / not helpful feedback controls and ask-secretary action.

## Exit criteria
- At least one uploaded society document can be indexed and queried.
- Bot answers include a source citation.
- Voice input reaches the same answer flow as text input.
- Every query and feedback action is logged.
- Secretary can see processing state and reindex without leaving the admin shell.

## Notes
- This is the product differentiator. Do not move on until the citation and fallback behavior are reliable.
- Keep founder / ops cost tooling out of this session; it belongs to the later super-admin track.
