# LLM Provider Configuration Guide

This guide explains how to configure different LLM providers for the Panchayat bot backend.

## Overview

The backend supports 4 LLM provider options:

| Provider | Cost | Speed | Quality | API Key Source |
|----------|------|-------|---------|-----------------|
| **local** (default) | Free ✅ | Fast ⚡ | Good for matching | None needed |
| **openai** | Paid $ | Medium | Excellent | [OpenAI](https://platform.openai.com/api-keys) |
| **gemini** | Free/Paid | Medium | Very Good | [Google Makersuite](https://makersuite.google.com/app/apikeys) |
| **openrouter** | Free/Paid | Medium | Excellent | [OpenRouter](https://openrouter.ai/keys) |

---

## Local (Default, No API Key Required)

**Best for:** Starting out, development, free tier.

### What it does:
- ✅ Uses hash-based embeddings (48 dimensions, fast)
- ✅ Template-based answer generation (extracts from chunks)
- ✅ Fully free, no API calls
- ⚠️ Answers are less natural than LLM-based

### Configuration:
Add to `.env`:
```env
LLM_PROVIDER=local
```

That's it! No other config needed.

---

## Google Gemini API (Recommended for Quality)

**Best for:** Best balance of quality and cost.

### Why Gemini?
- 🎯 Free tier available (1M tokens/month free)
- 📝 Better natural language generation than local
- 🚀 Fast response times
- 💰 Pay-as-you-go after free tier

### Get API Key:
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikeys)
2. Click **Create API Key**
3. Copy the key

### Configuration:
Add to `.env`:
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_EMBEDDING_MODEL=embedding-001
GEMINI_LLM_MODEL=gemini-1.5-flash
```

### Models available:
- **Embeddings:** `embedding-001`
- **LLM:** `gemini-1.5-flash` (fast, free), `gemini-1.5-pro` (more capable, paid)

### Cost estimate:
- Free tier: 1M embeddings + 1M input tokens + 400K output tokens per month
- Paid: ~$0.075 per 1M embeddings, ~$0.075 per 1M input tokens

---

## OpenRouter (Flexible, Many Models)

**Best for:** Flexibility, avoiding vendor lock-in, free models available.

### Why OpenRouter?
- 🎯 Free models available (e.g., `google/gemini-1.5-flash:free`)
- 🔄 Switch models easily without code changes
- 💪 Access to 200+ models (Claude, Gemini, Grok, etc.)
- 📊 Great analytics dashboard

### Get API Key:
1. Go to [OpenRouter.ai](https://openrouter.ai/)
2. Sign up
3. Go to [Keys](https://openrouter.ai/keys)
4. Create new key
5. Copy the key

### Configuration:
Add to `.env`:
```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=google/gemini-1.5-flash:free
```

### Free models available:
- `google/gemini-1.5-flash:free` (recommended)
- `meta-llama/llama-2-7b-chat:free`
- `mistralai/mistral-7b-instruct:free`

### Paid models:
- `anthropic/claude-3-5-sonnet` (excellent)
- `gpt-4-turbo`
- `gpt-4o`

### Cost estimate:
- Free models: $0
- Paid: Varies by model, generally cheaper than direct API

---

## OpenAI (Optional, Legacy Support)

**Best for:** If you already have OpenAI credits.

### Configuration:
Add to `.env`:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL_NAME=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

### Cost estimate:
- Embeddings: ~$0.02 per 1M tokens
- LLM: ~$0.15 per 1M input, ~$0.60 per 1M output tokens

---

## Quick Setup Examples

### Example 1: Start with Local (Free)
```env
# .env
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_KEY=your_key
SUPABASE_JWT_SECRET=your_jwt_secret
AUTH_BYPASS_OTP=true

# No LLM config needed! Defaults to local
```

Start backend:
```bash
cd backend
python main.py
```

✅ All features work, answers are template-based, completely free.

---

### Example 2: Add Gemini (Recommended)
1. Get free API key from [Google AI Studio](https://makersuite.google.com/app/apikeys)
2. Update `.env`:
```env
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_KEY=your_key
SUPABASE_JWT_SECRET=your_jwt_secret
AUTH_BYPASS_OTP=true

# Gemini config
LLM_PROVIDER=gemini
GEMINI_API_KEY=AIzaSyDxxxxxxxxxxxxx
GEMINI_EMBEDDING_MODEL=embedding-001
GEMINI_LLM_MODEL=gemini-1.5-flash
```

3. Install dependency:
```bash
pip install google-generativeai
```

4. Start backend:
```bash
python main.py
```

✅ Bot will now use Gemini for better answers. Free tier covers ~1000 questions/month.

---

### Example 3: Use OpenRouter for Maximum Flexibility
1. Create account at [OpenRouter.ai](https://openrouter.ai/)
2. Get API key
3. Update `.env`:
```env
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_KEY=your_key
SUPABASE_JWT_SECRET=your_jwt_secret
AUTH_BYPASS_OTP=true

# OpenRouter config
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxx
OPENROUTER_MODEL=google/gemini-1.5-flash:free
```

4. Start backend:
```bash
python main.py
```

✅ Using free Gemini model via OpenRouter. Can switch to paid models anytime by updating `OPENROUTER_MODEL`.

---

## How the System Works

### Text Extraction & Chunking (Always Local)
- PDF/DOCX text extraction: Local (PyPDF2, python-docx)
- Text cleaning & chunking: Local (regex-based)
- Status: Always works regardless of LLM provider

### Embedding Generation (Provider-Specific)
1. **Local:** Hash-based 48-dim vectors (instant, free)
2. **Gemini:** 768-dim embeddings via Google Generative AI API
3. **OpenRouter:** Falls back to local (doesn't support embeddings)

### Answer Generation (Provider-Specific)
1. **Local:** Template: "Based on [doc] ([section]), [excerpt]"
2. **Gemini:** Prompts Gemini to generate natural response from chunks
3. **OpenRouter:** Prompts OpenRouter model (Gemini, Claude, etc.) to generate response

### Fallback Behavior
- If API key missing: Falls back to local
- If API call fails: Falls back to local
- If model unavailable: Falls back to local

✅ **Always works**, API is optional for enhancement.

---

## Switching Providers

To switch from local to Gemini:

1. **Get API key** from [makersuite.google.com/app/apikeys](https://makersuite.google.com/app/apikeys)
2. **Update `.env`:**
```bash
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key
```
3. **Restart backend:**
```bash
python main.py
```

New queries will use Gemini. Existing embeddings (local hash-based) stay as-is; they still work fine for retrieval.

---

## Performance Comparison

### Local (Default)
```
Document processing: 5-10 sec (extraction + chunking + embedding)
Query latency: 100-300 ms (embedding + search)
Cost per query: $0
Max monthly queries: Unlimited
```

### Gemini
```
Document processing: 10-15 sec (extraction + chunking + Gemini embedding)
Query latency: 500-1000 ms (Gemini embedding + search + answer generation)
Cost per query: ~$0.0001 (free tier first 1M)
Max monthly queries: ~1M free, unlimited paid
```

### OpenRouter (Free Models)
```
Document processing: 5-10 sec (local embedding only, no API calls for indexing)
Query latency: 1000-2000 ms (local embedding + search + OpenRouter LLM)
Cost per query: $0 (free models)
Max monthly queries: Unlimited
```

---

## Monitoring & Troubleshooting

### Check which provider is active:
```bash
# Backend logs will show:
# Using LLM provider: local
# or
# Using LLM provider: gemini
# or
# Using LLM provider: openrouter
```

### API key issues:
```
Error: GEMINI_API_KEY not set
→ Add to .env and restart backend

Error: Gemini embedding failed: ...
→ Check API key validity
→ Check free tier usage
→ System falls back to local automatically
```

### Query performance:
- Local: Instant
- Gemini: 500-1000 ms (good)
- OpenRouter: 1-2 sec (acceptable)

If slow, try local or reduce chunk count.

---

## Cost Calculator

### Monthly cost for 100 queries:

**Local:**
- Cost: $0
- Processing: Instant
- Quality: Good

**Gemini (free tier):**
- Cost: $0 (first 1M tokens/month)
- Processing: 500-1000 ms per query
- Quality: Excellent

**OpenRouter (free models):**
- Cost: $0
- Processing: 1-2 sec per query
- Quality: Excellent

**OpenAI:**
- Cost: ~$0.05/month
- Processing: 500-1000 ms per query
- Quality: Excellent

---

## Recommendations

| Scenario | Provider |
|----------|----------|
| **Just getting started** | Local (free, no setup) |
| **Small pilot (< 100 queries/month)** | Gemini (free tier) |
| **Production (100-10k queries/month)** | Gemini (paid) or OpenRouter free |
| **Large scale (10k+ queries/month)** | OpenRouter (paid models) or Gemini |
| **Cost-sensitive** | OpenRouter (free models) |
| **Highest quality** | OpenRouter (Claude) or OpenAI |

---

## Next Steps

1. **Default Setup:** Backend works out-of-box with local provider
2. **Optional Enhancement:** Add Gemini API key for better answers
3. **Test:** Upload a document, ask a question
4. **Monitor:** Check response times, cost usage

Happy building! 🚀
