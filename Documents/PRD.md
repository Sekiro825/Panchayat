# 📋 PANCHAYAT — Product Requirements Document (PRD)
**Version:** 1.0  
**Last Updated:** April 2026  
**Status:** Active  
**Authors:** Panchayat Founding Team

---

## TABLE OF CONTENTS
1. Executive Summary
2. Problem Statement
3. Target Users & Personas
4. User Stories
5. Functional Requirements
6. Non-Functional Requirements
7. MVP Scope & Out of Scope
8. Success Metrics
9. Assumptions & Risks

---

## 1. EXECUTIVE SUMMARY

Panchayat is an AI-powered operating system for residential housing societies in India. It centralises communication, governance, vendor management, and community intelligence into a single cross-platform application (iOS, Android, Web).

The core differentiator is a RAG (Retrieval-Augmented Generation) AI brain that has read every document, rule, and resolution belonging to a specific society — and can answer any resident's question in plain language, in their preferred language, via text or voice.

**Target Market:** 50,000+ housing societies in Mumbai (Maharashtra Co-operative Societies Act). Expanding to Pune, Bengaluru, Delhi NCR in Year 2.

**Business Model:** B2B SaaS. Sold to the Managing Committee/Secretary. Freemium with paid tiers at ₹2,500–₹6,000/society/month.

---

## 2. PROBLEM STATEMENT

### 2.1 Primary Problems

| Problem | Impact | Current Workaround |
|---------|--------|-------------------|
| Rules and bye-laws are unread/unknown | Constant conflicts, secretary fatigue | Resident calls secretary personally |
| Communication buried in WhatsApp | Critical notices missed | Multiple redundant WhatsApp groups |
| No structured complaint system | Disputes escalate, no accountability | Verbal complaints, WhatsApp arguments |
| Vendor management is word-of-mouth | No accountability, no history | Neighbour asks neighbour |
| Event coordination is manual | Tasks fall through cracks | Notebook + phone calls |
| Financial opacity | Resident distrust | Annual AGM paper report |

### 2.2 Core Insight

Every society needs an **intelligent operating system**, not just another notice board. The difference is that Panchayat *reasons* about your society's specific rules — it doesn't just display information.

---

## 3. TARGET USERS & PERSONAS

### Persona 1: The Secretary (Primary Buyer)
- **Name:** Ramesh Mehta, 55 years old
- **Role:** Honorary Secretary, 180-flat society in Andheri
- **Pain:** Spends 2-3 hours/day answering the same questions. Manages 5 WhatsApp groups. Typed AGM minutes by hand last year.
- **Goal:** Run the society efficiently without it consuming his retirement time
- **Tech comfort:** Uses WhatsApp and YouTube. Has a smartphone. Not a power user.
- **Decision power:** Full authority to adopt Panchayat for his society.

### Persona 2: The Resident (Primary End User)
- **Name:** Priya Sharma, 32 years old
- **Role:** Flat owner, working professional, Powai
- **Pain:** Doesn't know parking rules. Got into a dispute with neighbour. Nobody responded to her water leakage complaint.
- **Goal:** Quick answers, accountability, and peace.
- **Tech comfort:** Power smartphone user. Uses Swiggy, GPay, Instagram daily.
- **Decision power:** No purchase authority, but drives engagement/churn through adoption.

### Persona 3: The Senior Resident
- **Name:** Sunita Joshi, 68 years old
- **Role:** Resident, retired, Dadar
- **Pain:** Can't type queries easily. Doesn't know who to call for problems.
- **Goal:** Simple help when she needs it
- **Tech comfort:** Voice calls only. Has a smartphone but uses only WhatsApp.
- **Key requirement:** Voice-first interface is non-negotiable for this persona.

### Persona 4: The Committee Member
- **Name:** Vijay Patil, 48 years old
- **Role:** Treasurer, managing committee
- **Pain:** Manually tracks maintenance payments in Excel. Residents dispute charges.
- **Goal:** Transparent financial management, faster complaint resolution
- **Key requirement:** Analytics dashboard showing society health.

---

## 4. USER STORIES

### 4.1 Secretary Stories

| ID | As a secretary, I want to... | So that... | Priority |
|----|------------------------------|-----------|----------|
| S-01 | Upload bye-laws/AGM minutes as PDF | The AI bot has accurate, specific information about our society | P0 |
| S-02 | Post categorised notices with one tap | All residents are instantly notified and notices don't get buried | P0 |
| S-03 | See who has read each notice | I know who to follow up with | P1 |
| S-04 | View all open complaints in a dashboard | Nothing falls through cracks | P0 |
| S-05 | Assign complaints to specific committee members | Accountability is clear | P0 |
| S-06 | Add/remove residents from the society | Roster stays accurate after move-ins/move-outs | P1 |
| S-07 | See a monthly analytics report automatically emailed to me | I can show the committee progress without manual effort | P1 |
| S-08 | Set up category-to-committee routing rules once | Complaints auto-route forever after | P1 |

### 4.2 Resident Stories

| ID | As a resident, I want to... | So that... | Priority |
|----|------------------------------|-----------|----------|
| R-01 | Ask the bot any question about society rules via text | I get instant answers without calling the secretary | P0 |
| R-02 | Send a voice note and get an answer | I don't have to type on a small screen | P0 |
| R-03 | Raise a complaint with photos and description | The right person sees it and acts on it | P0 |
| R-04 | Raise a complaint anonymously | I don't fear retaliation from neighbours | P0 |
| R-05 | Track my complaint status in real time | I'm not wondering if anyone saw it | P0 |
| R-06 | Browse the verified vendor directory | I can find a plumber at 11pm without asking 10 neighbours | P1 |
| R-07 | Rate a vendor after using them | Other residents benefit from my experience | P1 |
| R-08 | Get push notifications for important notices | I don't miss critical society updates | P0 |
| R-09 | See the full history of notices since I moved in | I can onboard myself without asking the secretary | P1 |
| R-10 | Volunteer for events and see my assigned tasks | I'm organised and don't need follow-up calls | P2 |

### 4.3 Committee Stories

| ID | As a committee member, I want to... | So that... | Priority |
|----|--------------------------------------|-----------|----------|
| C-01 | See complaints assigned to me | I know my responsibilities | P0 |
| C-02 | Update complaint status and add resolution notes | Residents and the secretary can track progress | P0 |
| C-03 | View the society health dashboard | I can identify patterns and problems proactively | P1 |
| C-04 | Manage the vendor directory | We only show verified, quality vendors | P1 |
| C-05 | Record AGM meetings and auto-generate minutes | We don't spend 3 hours writing minutes after every AGM | P2 |

---

## 5. FUNCTIONAL REQUIREMENTS

### 5.1 Authentication & Onboarding

#### FR-AUTH-01: Phone OTP Login
- Login via Indian mobile number (10 digits)
- OTP sent via SMS (Twilio/MSG91)
- OTP valid for 5 minutes, max 3 attempts
- JWT token issued after successful OTP, expires in 30 days
- Refresh token mechanism for seamless re-auth

#### FR-AUTH-02: Society Registration (Secretary)
- Secretary enters society name, address, pincode, total flats
- System generates unique 6-character society code (e.g., PALM42)
- Secretary gets admin role automatically
- Secretary can upload society documents immediately after registration

#### FR-AUTH-03: Resident Self-Registration
- Resident downloads app → enters society code OR scans QR code
- Enters flat number + phone OTP verification
- Secretary receives notification: "Flat 402 - Priya Sharma requests to join"
- Secretary approves/rejects with one tap
- On approval, resident gets access and a welcome push notification

#### FR-AUTH-04: Role Management
- Roles: Resident, Committee Member, Secretary, Super Admin (Panchayat team)
- Secretary can promote any resident to Committee Member
- Committee members have elevated complaint management access
- Role changes take effect immediately, old JWT invalidated

---

### 5.2 RAG Bot (AI Brain)

#### FR-BOT-01: Document Upload & Processing
- Supported formats: PDF, DOCX, TXT
- Max file size: 50MB per document
- Secretary uploads document → system immediately begins processing
- Processing pipeline:
  1. Extract text (PyMuPDF for PDFs, python-docx for DOCX)
  2. Clean and chunk text (512 token chunks, 50 token overlap)
  3. Generate embeddings (OpenAI text-embedding-3-small)
  4. Store in pgvector with society_id tag
  5. Mark document as indexed
- Secretary receives push notification when indexing complete
- Multiple documents supported per society (bye-laws + AGM minutes + circulars)

#### FR-BOT-02: Text Query
- Resident types question in chat interface
- System performs vector similarity search across society's documents (top-5 chunks)
- GPT-4o-mini generates answer using retrieved context
- Response MUST include:
  - The answer in plain language
  - Source citation (document name + section/page)
  - "I'm not certain — please verify with your secretary" if confidence is low
- Response time target: < 3 seconds
- If no relevant documents found: "I don't have information about this in your society's documents. Please contact your secretary."

#### FR-BOT-03: Voice Query
- Resident taps microphone button and speaks
- Expo AV records audio → sends to Whisper API
- Transcribed text flows into standard FR-BOT-02 pipeline
- Response displayed as text
- Optional: TTS playback of response (browser/Expo Speech)
- Voice recording max duration: 60 seconds
- Languages supported: English, Hindi, Marathi (Whisper handles all three)

#### FR-BOT-04: Query Logging
- Every query logged to `bot_interactions` table (see System Design)
- Fields: query text, query type, response, sources cited, response_time_ms
- "Was this helpful?" thumbs up/down shown after every response
- User feedback stored against the interaction
- Unanswered/escalated queries flagged for secretary review

#### FR-BOT-05: Bot Accuracy Safeguards
- Never answer questions outside the society's uploaded documents
- Always show source document name and section
- Fallback message when uncertain: "I'm not confident about this. Here's what I found: [partial answer]. Please verify with your secretary."
- Human escalation: "Ask Secretary" button on every response — triggers a notification to the secretary with the original question
- Secretary can answer and the reply goes back to the resident in-app

---

### 5.3 Notice Board

#### FR-NOTICE-01: Post Notice
- Secretary/committee can post notices
- Required fields: Title, Body, Category (Maintenance / Event / Emergency / General / Rule)
- Optional: Expiry date (notice auto-archives), Pin to top
- Emergency notices get a distinct red visual treatment and high-priority push notification
- Rich text body (bold, bullet points, links)

#### FR-NOTICE-02: Push Notifications
- All active residents notified via Expo Notifications on new notice
- Emergency category: sends even if user has muted general notifications
- Notification payload includes notice title and category
- Deep link: tapping notification opens the specific notice

#### FR-NOTICE-03: Read Tracking
- System records which user_ids have opened each notice
- Secretary dashboard shows: "47 of 120 residents read this"
- Unread count badge on notice board tab

#### FR-NOTICE-04: Notice History
- All notices stored permanently (unless explicitly deleted by secretary)
- Searchable by keyword, filterable by category and date
- New residents can see full historical notice archive from before they joined

---

### 5.4 Complaint & Request System

#### FR-COMP-01: Raise Complaint
- Any resident can raise a complaint
- Required: Category (Plumbing / Electrical / Parking / Noise / Cleanliness / Security / Other), Description
- Optional: Photos (up to 5, stored in Supabase Storage), Is Anonymous
- AI auto-categorizes if resident selects "Other" based on description text
- On submission: complaint ID generated, confirmation push sent to resident

#### FR-COMP-02: Auto-Routing
- Secretary pre-configures routing rules once: "Plumbing → Vijay Patil, Parking → Sunita Desai"
- System auto-assigns complaint to mapped committee member on submission
- Assigned member receives push notification: "New parking complaint from Flat 302"
- If no route configured: goes to secretary by default

#### FR-COMP-03: Status Tracking
- Statuses: Open → Assigned → In Progress → Resolved → Closed
- Each status change triggers push to complaint-raiser (unless anonymous)
- Committee member can add resolution notes at each stage
- Resident can reopen a closed complaint within 7 days

#### FR-COMP-04: Anonymous Complaints
- If anonymous, resident identity hidden from committee/secretary
- System still tracks user_id internally (for abuse prevention — 3 false reports = flag)
- Complaint handled identically otherwise
- Resolution notification sent to original user without revealing their identity

#### FR-COMP-05: Escalation
- If complaint stays in "Open" or "Assigned" for > 48 hours: auto-escalate to secretary
- Secretary receives: "3 complaints unresolved for >48hrs" daily digest
- Escalation visible on complaint card as a red "Overdue" badge

---

### 5.5 Vendor Directory

#### FR-VENDOR-01: Vendor Listing
- Each vendor entry: Name, Phone, Category (Plumber/Electrician/Carpenter/Pest Control/AC Repair/Other), Society-verified badge, Avg rating, Review count, Last called date/flat
- Two tiers: Society-specific vendors (added by that society) and Platform-verified vendors (Panchayat-verified, city-wide)
- Bot can query the vendor directory when asked

#### FR-VENDOR-02: Add/Edit Vendor
- Any resident can suggest a vendor (goes to committee for approval)
- Committee/secretary can directly add and mark as verified
- Phone number de-duplication within society

#### FR-VENDOR-03: Ratings & Reviews
- After calling a vendor (tracked or self-reported), resident can rate 1-5 stars + text review
- Ratings are society-scoped (Ramesh Plumbing might be 4.5★ in Palm Springs but unrated in Sunrise Towers)
- Secretary can remove abusive reviews

#### FR-VENDOR-04: Bot Integration
- Bot searches vendor table when query contains relevant keywords
- Bot response format: "Ramesh Plumbing (4.5★, 23 society reviews) — 98XXXXXX. Last called by Flat 302 on March 15."

---

### 5.6 Event Management

#### FR-EVENT-01: Create Event
- Title, description, date/time, location, type (Ganpati/Diwali/AGM/Sports/Other)
- Budget allocation field
- Organiser assigned automatically to creator

#### FR-EVENT-02: Task Management
- Create subtasks within an event (e.g., "Buy decorations", "Book caterer", "Print invites")
- Assign subtask to a resident (they get notified)
- Mark task complete
- Progress bar on event card showing % tasks done

#### FR-EVENT-03: Volunteer Sign-Up
- Residents can volunteer for an event
- Volunteer list visible to organiser
- Organiser can assign specific volunteers to specific tasks

#### FR-EVENT-04: Budget Tracking
- Track expenses against allocated budget
- Committee can log expenses with amount, description, receipt photo
- Over-budget warning when expenses exceed 90% of allocation

---

### 5.7 Admin Panel (Secretary Web Dashboard)

#### FR-ADMIN-01: Society Overview
- Total residents, flats occupied, pending approvals
- Monthly bot query count, top 5 questions
- Open complaints count + avg resolution time
- Notices posted this month + avg read rate

#### FR-ADMIN-02: Resident Management
- View/search resident roster
- Approve/reject join requests
- Edit resident details, change roles
- Deactivate accounts for moved-out residents

#### FR-ADMIN-03: Document Management
- Upload/delete/replace society documents
- See indexing status (Processing / Indexed / Failed)
- Re-trigger indexing if document updated

#### FR-ADMIN-04: Analytics Dashboard
- DAU/WAU/MAU charts per month
- Bot: query volume, helpful vs not-helpful ratio, top unanswered questions
- Complaints: open/resolved ratio, avg resolution time, category breakdown
- Vendor: most-called vendors, categories requested
- Notices: read rates by category

---

## 6. NON-FUNCTIONAL REQUIREMENTS

### 6.1 Performance
| Requirement | Target |
|-------------|--------|
| Bot response time (P95) | < 3 seconds |
| App cold start time | < 2 seconds |
| API response time (non-AI endpoints) | < 500ms |
| Push notification delivery | < 5 seconds |
| PDF indexing time | < 60 seconds for 100-page document |
| App crash rate | < 0.1% of sessions |

### 6.2 Scalability
| Requirement | Target |
|-------------|--------|
| Societies supported (Year 1) | Up to 500 |
| Concurrent users per society | Up to 50 |
| Total concurrent platform users | Up to 10,000 |
| Document storage per society | Up to 500MB |
| Bot queries per society/day | Up to 500 |

### 6.3 Security
- All data encrypted at rest (Supabase AES-256)
- All data encrypted in transit (TLS 1.3)
- Row-Level Security enforced at database level — no society can access another's data
- Phone OTP authentication only (no passwords)
- API keys stored as environment variables, never in code
- Rate limiting on all API endpoints (100 req/min per user)
- OWASP Top 10 compliance
- Anonymous complaint data: internal user_id stored but never exposed via API

### 6.4 Availability
- Target uptime: 99.5% (allows ~44 hours downtime/year)
- Graceful degradation: if AI is down, core features (notices, complaints) still work
- Maintenance windows: Sunday 2-4am IST
- Database backups: daily automated backups retained for 30 days

### 6.5 Accessibility
- Minimum tap target size: 44x44px (WCAG 2.1)
- Colour contrast ratio: minimum 4.5:1
- Voice interface as primary alternative to text
- Font size: minimum 14px body text, scalable with device settings
- Error messages in plain language (no technical jargon)

### 6.6 Localisation
- MVP: English
- Phase 2: Hindi, Marathi
- Date/time: IST (UTC+5:30) across all displays
- Currency: INR ₹ formatting
- Phone numbers: +91 prefix handling

---

## 7. MVP SCOPE & OUT OF SCOPE

### In Scope (MVP — Month 1-3)

| Feature | Description |
|---------|-------------|
| RAG Bot | Text + voice queries against society documents |
| Notice Board | Post, notify, track reads |
| Complaint System | Raise, route, track, resolve |
| Vendor Directory | Manual directory + ratings + bot integration |
| Secretary Admin Panel | Web-based, resident management + basic analytics |
| Cross-Platform App | iOS + Android via Expo, Web via Expo web export |
| Auth | Phone OTP via Supabase |
| Analytics | Event tracking via Mixpanel (basic) |

### Out of Scope (MVP)

| Feature | Reason | When |
|---------|--------|------|
| Payment collection | PCI compliance complexity | Month 7+ |
| Visitor management | MyGate's territory | Year 2 |
| Real-time resident chat | Becomes WhatsApp | Never (by design) |
| Native Swift/Kotlin apps | Unnecessary at this scale | Year 2 if needed |
| Multi-language (Hindi/Marathi) | Post-pilot | Month 4-6 |
| Full accounting/ERP | Too complex | Month 10+ |
| AGM voting system | Regulatory complexity | Month 7+ |
| WhatsApp bot integration | API costs + complexity | Month 4-6 |

---

## 8. SUCCESS METRICS

### 8.1 Product-Market Fit Signal
- **Primary:** Secretary NPS score ≥ 8 at 3 months
- **Secondary:** 30%+ weekly active residents within a society at 6 months
- **Tertiary:** Societies that joined stay active (churn < 5%/month)

### 8.2 Engagement Metrics

| Metric | 3M Target | 6M Target | 12M Target |
|--------|-----------|-----------|------------|
| Societies onboarded | 5 | 20 | 100 |
| App downloads | 500 | 3,000 | 15,000 |
| DAU per society | 10% | 20% | 30%+ |
| Bot queries/society/month | 50 | 150 | 300+ |
| Bot helpful rate | >60% | >75% | >85% |
| Complaint resolution time | — | <48h | <24h |

### 8.3 Business Metrics

| Metric | 6M Target | 12M Target |
|--------|-----------|------------|
| Paying societies | 5 | 50 |
| Monthly revenue | ₹12,500 | ₹1,25,000 |
| Gross margin | 70% | 80% |
| CAC (cost to acquire 1 society) | ₹5,000 | ₹3,000 |
| LTV per society | ₹60,000 | ₹90,000 |

---

## 9. ASSUMPTIONS & RISKS

### 9.1 Assumptions
- Secretaries have smartphones capable of running React Native apps (Android 9+, iOS 14+)
- Societies have existing PDFs of their bye-laws (most do — required by law)
- Indian phone numbers are reliable enough for OTP authentication
- Residents will download a dedicated app if the secretary asks them to (trust in secretary is high in Mumbai societies)

### 9.2 Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Secretary doesn't adopt | High | Fatal | Do the first 5 onboardings manually. You personally digitize their docs. |
| RAG bot gives wrong legal answer | Medium | High | Always cite source. Prominent "verify with secretary" disclaimer. No legal advice framing. |
| App Store review rejection | Low | Medium | Keep content-appropriate. No sensitive permissions requested at install. |
| WhatsApp inertia | High | Medium | Build WhatsApp bot in Phase 2 so residents don't have to leave WhatsApp. |
| Data breach | Low | Fatal | Supabase RLS, encryption at rest, no sensitive PII beyond name/phone/flat. |
| Budget overrun | Medium | High | Cache AI responses aggressively. GPT-4o-mini is 10x cheaper than GPT-4o. |
| Competitor copies feature | Medium | Low | Data moat. After 6 months of usage, your vector embeddings + interaction history make it very hard to replicate. |
