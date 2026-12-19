# GroundedOps

A support assistant that answers customer questions from a company's own
manuals, and checks every answer against the pages it came from before
anyone sees it. Each answer cites the manual and page. When the manuals
don't support an answer, it says so and offers a person instead of guessing.

It runs online with DeepSeek, OpenAI, Claude or a company LLM gateway, or
fully offline on local models through Ollama. Customers use it through a
one-tag website widget; the support team runs it from an admin console.

**Videos and a walkthrough: https://hamzahrizvi.github.io/groundedops-docs/**

> **Just want to run it?** See [QUICKSTART.md](QUICKSTART.md). New to the
> console? See [USER_GUIDE.md](USER_GUIDE.md).

## See it working

![The widget answering a question from a product manual](docs/img/widget-demo.gif)

A visitor picks a product, asks in their own words, and gets an answer with
the manual and page it came from. These are real answers from real product
manuals; nothing is mocked.

| | |
|---|---|
| ![Launcher on a host page](docs/img/01-launcher.png) | **One `<script>` tag.** The widget sits on any page and opens on click. |
| ![Choosing a product range](docs/img/03-ranges.png) | **Scope first.** Free typing waits until a product is chosen, so every search runs against the right manuals instead of the whole library. |
| ![Suggested questions for the chosen product](docs/img/05-faq-suggestions.png) | **Reviewed answers first.** Curated FAQs for that product are offered before any model is called, badged "Reviewed" only when a person approved them or they were checked against the manual. |
| ![An answer with its sources expanded](docs/img/07-sources-expanded.png) | **It shows its working.** The answer cites the manual and the exact pages, with the original PDF one click away. |

An answer that cannot be verified against the retrieved pages is **not
shown**. The visitor is told so and offered a person:

![A refusal that offers a route to support](docs/img/08-refusal.png)

## How an answer is made

Small models hallucinate when the retrieved pages are thin or off-topic.
GroundedOps decides whether it can answer before writing anything, then
checks what it wrote.

```
Upload → Parse (per page, OCR for scanned pages) → Chunk (steps, tables, headings kept whole)
       → Embed (gte-modernbert) → ChromaDB      (originals kept for download)
                                   │
Question → rewrite follow-ups to stand alone (session-scoped memory)
                                   │
                          reviewed FAQ check
                   ┌──────────┬──────────┬──────────┐
               near-exact  plausible   nothing close
                 serve      ask "did     continue
                            you mean?"
                                   │
        Hybrid search (BM25 + dense, RRF-merged) → cross-encoder rerank
                                   │
                          confidence gate
                   ┌──────────┬──────────┬──────────┐
                 "none"   "ambiguous"  "confident"
                 refuse    ask which    write the answer
                           product      (routed: extract / fast /
                                         accurate / reasoning)
                                   │
              check against the sources (NLI cross-encoder,
              plus a second-opinion check on held-back answers)
                                   │
              not supported? → withhold, offer a person
                                   │
              answer + sources (manual, pages, download link)
```

## What's in it

**Widget.** One dependency-free `<script>` tag, plus a WordPress plugin the
console can export. Product picker, suggested questions, cited answers with
pictures cut from the manual, contact and sales forms, a hand-off to support
after a refusal, star ratings, and answers in the visitor's language.

**Console** (`/admin`). Products and documents, FAQs drafted from a manual by
AI and saved only after a person reviews them, a list of the questions the
bot couldn't answer (most-asked first), widget branding with a live preview,
answer-check settings, access limits, staff accounts, encrypted backups, and
a test chat that loads the real widget.

**Documents.** PDF, DOCX and TXT, parsed page by page. On-machine OCR for
scanned pages once an admin approves it. Optional Confluence sync with a
review step and an "internal only" flag. Document versions are tracked by
hash, and a failed re-index rolls itself back.

**Security.** Per-user accounts (Owner, Admin, Viewer) with scrypt-hashed
passwords, HMAC session tokens that end the moment an account is disabled,
Microsoft Entra ID and Google sign-in (OIDC with PKCE), API keys encrypted at
rest, and an admin surface that answers only the local network by default.
Visitor text is deleted after 90 days. See
[docs/it-reviewer-sheet.md](docs/it-reviewer-sheet.md).

**Cost control.** Provider failover with cooldowns, an email alert before a
provider runs out of credit, per-visitor quotas, signed widget tokens, and
FAQ answers that need no model call at all.

## Measured results

Each blind run uses new questions written from the manuals alone, so scores
from different runs aren't directly comparable. A 40-question run varies by
about 8 to 9 points between runs.

| What | Result | When / source |
|---|---|---|
| Blind test, 40 new questions | 36 right, 0 wrong (3 half right, 1 safely declined) | 19 Dec 2026, agent office run |
| Blind test, 77 new questions, current customer release | 64 right, 0 wrong | Dec 2026, agent office run |
| Blind test, 80 harder questions | 81.2%, against 92.9% for a model given each whole manual | 23 Nov 2026 |
| Second-opinion answer check | Answered questions 68% → 96% (57 questions × 3 runs) | [USER_GUIDE.md](USER_GUIDE.md) |
| Chat keeps product scope (v17.3) | 86.2% → 91.7% | [docs/v17.3-changes.md](docs/v17.3-changes.md) |
| Answers in other languages | French 96%, German 95%, Spanish 95% of the English score | 22 Oct 2026 |
| Cost and speed per answer | About $0.003 and a 12 s median on the hardest set (DeepSeek V4 Flash) | 23 Nov 2026 |

The blind runs use a hardware maker's product manuals, which are not in
this repository.

## Engineering

| | |
|---|---|
| Tests | 1,185 test functions in 153 files. `python run_tests.py` on this tree: **417 of 418 checks pass, 1 skipped** (`test_ui`, needs a browser and a running backend), 19 Dec 2026. |
| Scenarios | 25 multi-turn scenarios with 168 checks; 154 pass on this tree. CI fails below 148. |
| Evaluation | `eval.py`: a regression gate with a locked baseline, keyword checks and model-graded correctness. Blind, multilingual and image sets are run by the agent office. |
| CI | Every push, pull request and night: the test suite, the scenario gate, a hash-pinned dependency lock that must match `requirements.txt`, a `pip-audit` scan, and gitleaks over the tree and every commit. |
| Size | About 43,000 lines of Python in `src/` plus 27,600 lines of tests; the console (`admin.html`) and the widget are plain HTML and JS with no build step. |

### The agent office

Since October 2026 the product has been tested and improved by an "office"
of AI agents built with Claude Code and run on a schedule: a customer agent
writes blind questions from the manuals and grades the answers, a product
owner triages failures and approves work orders, a dev agent builds each fix
on its own branch, and security, audit and research agents review. A fix
merges only through a gate: no hidden "sibling" question may drop, no
previously right answer may turn wrong, the score may not fall more than 3
points, and security must clear the branch. A person approves every work
order; no agent pushes or releases.

From 8 October to 19 December 2026 the office raised 648 work orders and
284 agent-built fixes were merged through the gate. The office's own code
and records are not in this repository.

## About this repository

This is the **general product**: no customer's documents, product data or
settings. Development started on 1 June 2026 in a private repository (about
2,160 commits across all branches by December 2026). A customer line with
that customer's defaults and fixes is kept privately. The code here was
added on 19 December 2026 as a snapshot of the private `main` branch,
version 17.0 (see `VERSION`); the private history is not included.

The same repository serves the documentation website
(`index.html`, `media/`, `img/`) through GitHub Pages.

Built by [Hamzah Rizvi](https://hamzahrizvi.github.io), working with AI
coding agents (Claude Code and Codex).

## Code layout

```
install.cmd / install.ps1 / install.sh   one-time setup into a local .venv
run.cmd / run.ps1                        the Windows launcher (LAN, tunnel, test page)
serve.ps1                                keep-alive runner for a staging host
backup_daily.ps1                         scheduled encrypted backup with rotation
packaging/                               PyInstaller / Inno Setup files (parked)
tools/                                   one-off measurement and repair scripts
docs/                                    reviewer sheet, release notes, test reports
src/
  main.py               FastAPI app and the answer pipeline (/query, /query/stream)
  routes_*.py           route groups: widget, documents, faq, catalog, settings,
                        console, confluence, admin auth / keys / data
  widget_api.py         the public widget API; quota.py and policy.py set its limits
  parsing.py ocr.py     page-preserving text extraction, OCR for scanned pages
  chunking.py tables.py step-, table- and heading-aware chunking
  figures.py            pictures cropped from manuals and shown beside answers
  ingest.py reindex.py  parse → chunk → embed → store; rebuild with rollback
  retrieval_db.py       hybrid BM25 + dense search, RRF-merged, scope-aware
  reranker.py           cross-encoder rerank
  answerability.py      decide once, before writing, whether to answer
  clarify.py families.py  "which product do you mean?" and look-alike products
  router.py llm.py providers.py keystore.py
                        model routing, provider calls with failover, key storage
  grounding.py          the NLI check of every answer against its sources
  faq_store.py          reviewed answers, candidate matching, the gap list
  sales.py              cross-product questions ("which ones run on 24V?")
  language.py           non-English questions: search and verify in English
  accounts.py sso.py guards.py   staff accounts, work-account sign-in, access guards
  backup.py retention.py         encrypted backup and restore, visitor-text deletion
  eval.py eval_retrieval.py      evaluation gates
  admin.html nocturne/  the console
  widget/               the widget, its WordPress plugin and preview pages
  tests/                tests, fixtures and multi-turn scenarios
```

## Running the tests

```bash
cd src
python run_tests.py                         # no pytest needed
python tests/run_scenarios.py --min-pass 148
```

Tests that need the ML stack or a browser report `SKIP` rather than passing
silently, and a test file that fails to import counts as a failure.

## Quick start

Windows:

```
install.cmd                            one-time setup (Python 3.11+, fetched by winget if missing)
run.cmd                                run on this PC + LAN + Cloudflare tunnel + test page
run.cmd -Local -NoTunnel -NoTestPage   plain local run at http://127.0.0.1:8000
```

macOS / Linux:

```bash
./install.sh
cd src && ../.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

The installer puts everything in a local `.venv`, asks for online or offline
mode and an API key, writes `src/.env`, and downloads the models so the first
question doesn't stall. Node is not needed. The console is at `/admin`; the
first visit creates the owner account. For an internet-facing install read
[STAGING.md](STAGING.md) first, and [TUNNEL_SETUP.md](TUNNEL_SETUP.md) for a
fixed Cloudflare address.

## Curated FAQ

Admin-curated Q/A pairs are checked before retrieval — instant, no LLM
call, and exactly what the admin approved.

The hard part is deciding what "matches" means, and two attempts at
deciding it automatically failed in production. Lexical matching only
fired on near-verbatim repeats, leaving the FAQ effectively dead. A
semantic matcher with a cross-encoder verifier then answered *"Does the
the X200 have WiFi or Ethernet ports?"* with the curated answer to *"Does
the X200 require an internet connection?"* — semantically adjacent,
factually opposite. The verifier was a passage-**relevance** ranker, for
which a high score on that pair is correct: the texts genuinely are about
the same topic. Relevance is not equivalence.

So the system now ranks candidates and asks:

> These FAQs match your query — please select the one you meant:

- Selecting one serves that entry **by id** — no re-matching, so a
  mismatch is structurally impossible.
- "None of these" logs a gap and answers from the documents instead.
- Only a near-verbatim match (≥0.95 lexical) auto-serves, which keeps
  repeat questions and tapped suggestion chips instant.

FAQ answers report `grounding_score: null` rather than claiming a
verification that never happened, and the response carries the matched
question so the UI can show it.

### FAQ management

| Endpoint | Purpose |
|---|---|
| `POST /faq` | Add a question by hand (409 on duplicate) |
| `PATCH /faq/{id}` | Edit the question text and/or the answer |
| `DELETE /faq/{id}` | Delete one entry |
| `DELETE /faq?product=X&confirm=true` | Bulk delete (refuses without `confirm`) |
| `POST /faq/generate` | Generate from documents — **merges**, never overwrites |
| `GET /faq/gaps` | Questions the FAQ couldn't answer, ranked by frequency |

`/faq/generate` is non-destructive by default: questions already present
in the same product scope are skipped (compared case- and
punctuation-insensitively) and existing answers are never touched, so it
is safe to press repeatedly. Pass `replace: true` for a deliberate
rebuild.

The **gap log** is the useful by-product of asking rather than guessing:
a user-confirmed list of questions your documentation is being asked but
your FAQ doesn't cover, prioritised by real demand. Each entry records how
the turn then ended (answered from the documents, refused, or asked back)
and what the assistant said, so the console can show "not answered",
"answered, no FAQ yet" and "flagged by visitors" separately. Questions
asked only by test runs (eval/live/preflight sessions, or scripts calling
/query without a console session) are hidden unless
"Include test runs" is ticked. `python -m log_report --since 7d` (or GET
`/admin/report`, the Overview's "Last 7 days" row) gives the weekly
resolved / refused / handed-off / speed counts.

> **Writing curated answers:** make them self-contained statements. "No,
> instant results with no internet requirement" reads as a fragment
> answering some other question. "The X200 does not require an internet
> connection; processing is local and results are instant" reads
> correctly on its own.

## Embeddable website widget

`src/widget/groundedops-widget.js` is a dependency-free,
single-file widget that adds a floating "ask a question" launcher to any
site. The backend serves it at `/widget/groundedops-widget.js`, and it
calls the public `/widget/*` API. `src/widget/groundedops-widget.php` wraps
it as a WordPress plugin, and the console can export a ready-to-install
plugin zip.

```html
<script
  src="https://your-host/widget/groundedops-widget.js"
  data-api="https://your-backend.example.com"
  data-title="Product support"
  data-agent-name="Assistant"
  data-accent="#1F6F5C"></script>
```

| Attribute | Purpose |
|---|---|
| `data-api` | **Required.** Backend base URL |
| `data-title` | Panel header text |
| `data-agent-name` | Name shown in the header |
| `data-avatar-url` | Header avatar image |
| `data-scope-product` | Restrict retrieval to one product key |
| `data-scope-category` | Restrict retrieval to one category key |
| `data-accent` | Accent colour |
| `data-greeting` | Opening message |
| `data-sales-email` | Shown when a visitor asks to speak to sales |

**Behaviour**

- **Guided onboarding.** Visitors pick an intent, then a category, then a
  product before free text is enabled — so every query is scoped and the
  backend never answers from the whole corpus by accident.
- **Suggested questions** are pulled from the curated FAQ for the chosen
  product. Tapping one is a verbatim match, so it answers instantly with
  no LLM call.
- **Disambiguation.** When the backend returns FAQ candidates, they're
  rendered as tappable options with a "none of these" fallback.
- **Session persistence.** Messages, scope and `session_id` survive a
  page refresh, with a continue-or-restart prompt.
- **Sources** show the document name, page numbers, and a download link.
- **Never holds an API key** — the backend chooses the model from its own
  config.

Because the widget runs on a different origin, the backend needs CORS —
set `WIDGET_ALLOWED_ORIGINS`.

> A page served over `https://` cannot call an `http://` API — browsers
> block it as mixed content. A public embed needs TLS on the backend.

## Source citations

Answers cite the page a fact came from and link to the original file:

> **X200 User Manual v7** — *pages 12, 14*
> Download source

This required capturing pages at parse time: text extraction previously
joined every page into one string, destroying page boundaries before
chunking ran, so no page number could exist downstream at any price.
Chunking is now per page, and originals are retained in
`SOURCE_FILE_DIR` and served by `GET /source_file/{filename}`.

`.docx` and `.txt` report page 1 rather than inventing pagination that
wouldn't match what the reader sees.

> **Requires a re-ingest.** Both page metadata and retained originals are
> produced at ingest time; documents indexed earlier have neither.

## Query routing

`router.py` classifies each query into a role (extract/fast/accurate/
reasoning) that determines which model handles it. This used to be
keyword-list matching, which had a structural weakness: a query that
didn't happen to contain one of the listed words got misclassified
regardless of actual intent ("list the steps to power on the hub" matched
none of the old checklist keywords despite obviously being one).

It's now semantic: a small set of canonical example queries per role is
embedded once using the same `sentence-transformers` model already
loaded for retrieval (no extra model, no extra LLM call), and incoming
queries are classified by nearest-neighbor cosine similarity
(`text_utils.classify_by_similarity`). This generalizes to paraphrasing
in a way a keyword list can't, and falls back to the general-purpose
"accurate" role — rather than crashing — if the embedding model can't be
loaded for any reason.

## Conversational features

**Query condensation (Rewrite-Retrieve-Read).** Multi-turn conversations
need a way to resolve follow-ups like "give me that from step 1" into
something retrieval can match against. Earlier versions tried to *guess*
whether a query was a follow-up using surface heuristics (word count, a
fixed pronoun keyword list) — this reliably misfired, since most
complete, self-contained questions are also short ("how to connect tablet
to hub" is 6 words). It's been replaced with the documented industry
pattern (Ma et al. 2023, [arXiv:2305.14283](https://arxiv.org/abs/2305.14283);
LangChain's "history-aware retriever"): every turn beyond the first, a
fast model is given the conversation history and the new message, and
explicitly instructed to return it **unchanged** if it's already
self-contained, or rewritten into a standalone query if it depends on
prior context. See `llm.condense_query`.

**Session-scoped memory.** Conversation history is keyed by a
caller-supplied `session_id` (`memory.py`), so one conversation's history
can't leak into an unrelated conversation's follow-up resolution. Every
real caller (the frontend, the widget, the test script) generates and
sends its own UUID; omitting `session_id` falls back to a shared
anonymous bucket, fine for one-off manual testing but with no session
isolation.

**Clarifying questions.** Retrieval confidence is classified into three
bands (`text_utils.retrieval_confidence_band`): `none` (refuse outright),
`ambiguous` (borderline score AND results scattered across 3+ distinct
sources — ask which section the user means), or `confident` (proceed).

**Rethink with a different model.** A `/query` call that names a provider
and model (`force_provider`, `force_model`) skips the router's automatic
choice and answers with that model from the same retrieved context, so
two models' answers can be compared directly.

**Answers state facts, not evidence.** The generation prompt forbids
referring to the source material at all — no "as indicated by the WiFi
Config section", no "the context does not specify". The reader can't see
the retrieval context, so describing it is meaningless to them and
undercuts the answer; sources are attached separately. A deterministic
cleanup pass strips anything that slips through.

**Clickable sources.** Each answer's `sources` field includes the
underlying chunk ids, a snippet, page numbers and a download URL per
source document. The widget shows them under the answer, and
`POST /source_chunks` returns the full retrieved passages for a source.

## Configuration

See [.env.example](.env.example) for the annotated full list.

| Variable | Default | Purpose |
|---|---|---|
| `BACKUP_PASSPHRASE` | *(none)* | Passphrase for unattended (cron) backups. Prompted for interactively otherwise; never taken as a CLI argument, which would land in shell history. |
| `BACKUP_ALLOW_PLAINTEXT` | *(unset)* | Permit an unencrypted export. Off: an archive holds password hashes and customer contact details. |
| `BACKUP_MAX_BYTES` | `4294967296` | Ceiling on what an uploaded archive may expand to. |
| `BACKUP_SNAPSHOT_DIR` | `backup_snapshots` | Where the automatic pre-restore snapshot is written. |
| `ADMIN_ALLOWED_IPS` | *(empty)* | Addresses or CIDR ranges (an entry ending in a dot, like `203.0.113.`, still works as a range) allowed to reach the admin console from outside the LAN. Empty keeps it LAN-only, which is the default and the safe answer. An allowlist in front of authentication, not instead of it. See [STAGING.md](STAGING.md). |
| `ADMIN_NETWORK_URL` | *(auto-detected)* | Exact console origin to advertise in the sidebar, e.g. `http://192.168.1.50:8000`. Set this when VPNs, proxies, or multiple adapters make automatic LAN-address selection ambiguous. |
| `BOOTSTRAP_TOKEN` | *(empty)* | Required in an `X-Bootstrap-Token` header for first-run root creation **over the network**. Unproxied/LAN setup needs no token. Clear it once the root account exists. |
| `TRUST_PROXY` | *(unset)* | Honour `X-Forwarded-For`. Set only with a proxy you control in front — otherwise the header is forgeable and anonymous quotas can be bypassed. |
| `ENABLE_HSTS` | *(unset)* | Ask browsers to stay on HTTPS. TLS terminates at the proxy; this app does not serve TLS. |
| `POLICY_PATH` | `policy.json` | Access limits changed from the defaults. Editable in the console under **Access & limits** — these env vars are only the *initial* value. |
| `QUOTA_MEMBER` | `25` | Starting daily credits for a signed-in customer. |
| `QUOTA_STAFF` | `500` | Starting daily credits for your own team. |
| `QUOTA_ANON_LLM` | `3` | Guest allowance, used only if guest AI is switched on. |
| `WIDGET_QUESTIONS_PER_SESSION` | `0` | Questions per conversation, 0 = unlimited. |
| `WIDGET_TOKENS_PER_SESSION` | `0` | Tokens per conversation, 0 = unlimited. |
| `SESSION_SECRET` | *(none)* | **Required.** Signs admin session tokens; sign-in refuses everything until it is set. `python -c "import secrets;print(secrets.token_hex(32))"` |
| `ALLOWED_EMAIL_DOMAIN` | (blank) | Accounts may only be created for this domain. Blank allows any. |
| `SESSION_TTL_SECONDS` | `43200` | How long a signed-in session lasts (12h). |
| `ACCOUNTS_PATH` | `accounts.json` | Account store. Gitignored, **not regenerable** — back it up. |
| `ACCOUNT_REQUESTS_PATH` | `account_requests.json` | Pending self-enrolment requests. Contains staff email addresses and scrypt password hashes; root backups include it with the account store. |
| `GENERATION_MODE` | `api` | `api` (Online) or `local` (Free) at boot |
| `ONLINE_PROVIDER` | `deepseek` | `deepseek` / `openai` / `anthropic` |
| `ONLINE_DEEPSEEK_MODEL` | `deepseek-v4-flash` | DeepSeek retired the `deepseek-chat` alias on 24 July 2026 |
| `DEEPSEEK_THINKING` | off | DeepSeek V4 thinks by default and bills the hidden reasoning tokens; answer-writing calls send `thinking: disabled`. Judgement calls (`llm.judging()`: the inference contract, re-answer passage selection, the unscoped router, and the verifier as `VERIFIER_THINKING` decides) think regardless. Set `on` to make every call think (3x the latency per call, measured). |
| `VERIFIER_THINKING` | auto | The LLM verifier thinks only when the question or answer is about flashes, LEDs, lights, beeps, colours or an error/fault/status code (`main._needs_judgement`) — the one kind of verdict thinking changed when measured, at 3–13x the time. `always` makes every verifier call think. |
| `PROVIDER_COOLDOWN_SECONDS` | `60` | A provider that failed to connect or answered 5xx is skipped for this long when the chain has another entry; `0` disables. |
| `MULTILINGUAL` | `1` | A question that looks non-English is translated to English for search and verification, and the verified answer is translated back (`language.py`; two fast model calls, on non-English turns only). `0` turns it off. |
| `PROVIDER_DEADLINE_SECONDS` | `120` | Wall-clock cap on one provider call (requests' timeout bounds connect and each read, not the total); past it the provider is treated as unreachable. `0` disables. |
| `FAQ_AUTO_SERVE_SOLE` | `0.92` | When exactly one curated candidate survives the content-word check at or above this semantic score, it is served rather than offered as a one-item menu. |
| `FAQ_SEMANTIC_SOLE_MIN` | `0.95` | A candidate sharing no content word with the question is kept only as the top entry at or above this score, and never a product overview. |
| `DOC_VOCAB_CACHE` | `doc_vocab.json` | Per-document word lists for the verbatim-table fallback, persisted so a refusal never re-reads a manual cover to cover. |
| `ONLINE_OPENAI_MODEL` | `gpt-4o-mini` | Override the OpenAI answering model. Also the model the backup escalation and console generations send on this slot (set it to the gateway's model name when the slot points at a company gateway). |
| `ONLINE_ANTHROPIC_MODEL` | `claude-sonnet-4-6` | Override the Anthropic answering model |
| `WIDGET_ALLOWED_ORIGINS` | `*` | Comma-separated CORS origins for the widget |
| `SOURCE_FILE_DIR` | `<repo>/documents` | Where original documents are retained |
| `CHROMA_DIR` | `./chroma_db` | Vector store location |
| `CONVO_DB_PATH` | `conversations.db` | Keep on a persistent disk |
| `FAQ_STORE_PATH` | `faq_store.json` | Curated FAQ |
| `FAQ_GAP_PATH` | `faq_gaps.json` | Unanswered-question log |
| `FAQ_ENABLED` | `on` | `off` sends every question through retrieval |
| `FAQ_AUTO_SERVE` | `0.95` | Serve without asking (near-verbatim only) |
| `FAQ_CANDIDATE_FLOOR` | `0.70` | Cosine floor to offer a candidate |
| `FAQ_CANDIDATE_LEX_FLOOR` | `0.70` | Lexical floor to offer a candidate |
| `FAQ_CANDIDATE_MARGIN` | `0.12` | Drop candidates far below the best match |
| `EXCLUDED_SOURCES` | *(empty)* | Comma-separated name fragments of internal documents, hidden from answering and download. Documents can also be marked internal in the console. |
| `CONTEXT_FLOOR_RATIO` | `0.5` | Relative score floor for context chunks |
| `CORPUS_DIR` | `corpus` | Folder ingested by `/ingest/reload_folder` |
| `EVAL_GRADER_PROVIDER` | `local` | Set to a provider for faster eval grading |
| `HF_HUB_OFFLINE` | unset | Set to `1` after first run to skip model revalidation |

Tune the FAQ floors from the logs — `FAQ serve` / `FAQ disambiguate` /
`FAQ miss` lines carry the actual scores.

## Evaluation

`eval.py` is a regression harness that gates changes: outcome checks
(answered / clarify / rejected), required and forbidden keywords,
LLM-graded correctness against reference facts, and a baseline diff that
fails the run on any regression.

The manuals used for development and testing are not included. With your own corpus: ingest
documents, write cases in `eval_cases.json`, lock a baseline
(`python eval.py --update-baseline`), then gate every change with
`python eval.py`.

Highlights of what the harness caught: silently wrong ground truth that
was masking a retrieval-disambiguation bug (fixed with breadcrumb chunk
enrichment); a fail-open safety hole where an off-domain query produced a
confident answer scoring 0.055 on grounding and was served anyway (the
grounding verdict is now enforced); and answer suppression of a *correct*
table lookup, fixed with a narrow lexical-containment rescue.

## Known limitations

- **Admin sign-in is per account, over the LAN.** The console uses staff
  accounts with levels (Viewer, Admin, Owner; `accounts.py`, `guards.py`);
  the old shared admin password is gone (the `x-admin-password` header now
  carries a session token). The admin surface answers only callers on the
  machine or LAN unless `ADMIN_ALLOWED_IPS` opens it, and sign-in is still
  required then.
- **`/source_file` and `/figure` trust direct callers.** A caller that
  comes through a proxy or tunnel needs a widget member token
  (`_TOKEN_GATED_PREFIXES` in `main.py`); a caller that reaches the server
  directly is not asked for one, so a server listening on a public address
  serves any retained document by filename. `EXCLUDED_SOURCES` keeps
  internal documents out.
- **`/query` has no per-caller limit.** It is not public: callers from
  outside the LAN get 404 unless `ADMIN_ALLOWED_IPS` lets them in (only
  `/widget` and `/health` are public). The public widget counts every
  answer against daily credits (`quota.py`: member 25, staff 500, settable
  in the console; anonymous visitors get FAQ lookups only, 60 per visitor
  and 200 per address a day).
- **Retention covers visitor text only.** `retention.py` deletes visitor
  text after `RETENTION_DAYS` (default 90; 0 turns it off): the question
  log (`logs.jsonl`, rotated at 10 MB, and its rotated files),
  conversations, feedback votes, unsent enquiries and the
  unanswered-question list. Documents, the FAQ, the index, staff accounts
  and quota counts are not touched.
- **Single tenant.** One collection, one FAQ, one configuration per
  instance, and `runtime_config` is process-wide. Two products can be
  scoped within an instance; two customers cannot share one.

- **Local model latency is high on CPU.** Acceptable for offline/low-volume
  use, not for interactive chat at scale. The widget realistically wants
  Online mode.
- **Local mode has no model fallback.** As of v3.0.0 a failed local
  generation fails the request rather than silently escalating to a
  third-party API. DeepSeek remains available as a deliberate choice
  (Online provider, or manual "Rethink").
- **Grounding-failure escalation still lives in `main.py`.** When a local
  answer is flagged and a key is present, it retries on an API provider.
  This is the one remaining automatic escalation path and is slated for
  removal for consistency with the `llm.py` change.
- **Ingest is single-worker**, and re-ingesting a large corpus is slow.
- **Document versions are content-addressed.** Every chunk carries the source
  SHA-256 and indexed timestamp. Replacing a same-name source writes the new
  version before retiring the old chunks, and the document manifest retains a
  compact version history. The Documents page flags missing, changed, or
  stale sources as needing re-indexing.
- **Full re-index has automatic rollback.** `reindex.py` captures the live
  collection before resetting it and restores that snapshot if any retained
  source cannot produce chunks. Keep the backend stopped while rebuilding;
  rollback protects processing failures, not a machine-level power loss.
- **Page-crossing passages are split** at the boundary, since chunking is
  per page. Retrieval usually returns both halves.
- **Table-heavy PDF sections** can still produce an occasional truncated
  checklist line. The complete fix is row-aware PDF table extraction.
- **`condense_query`'s rewrite quality** can only be verified against a
  live Ollama instance; there's no mocked-model test for it, by design.

## License

MIT. See [LICENSE](LICENSE).
