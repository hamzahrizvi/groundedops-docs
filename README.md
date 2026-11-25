# GroundedOps: documentation

GroundedOps is a support assistant that answers questions from product manuals.
It checks every answer against the pages it found before showing it. When the
manuals don't support an answer, it says so and offers a person instead of
guessing.

**Website with videos: https://hamzahrizvi.github.io/groundedops-docs/**

This repository holds the documentation, screenshots and videos only. The source
code is private and is available on request.

![The widget answering a question from a product manual](docs/img/widget-demo.gif)

## What it does

- **Answers come from the documents.** Questions are answered from the uploaded
  manuals. Each answer names the manual and the page it came from, and links to
  the original.
- **Checked before it is shown.** Every answer is tested against the retrieved
  pages. An answer the pages don't support is withheld.
- **Asks when unsure.** A question that could mean more than one thing gets a
  clarifying question instead of a guess.
- **One `<script>` tag.** An embeddable widget puts the assistant on any web
  page. There is also an admin console for documents, FAQs, users and reports.
- **Online or offline.** It runs on a hosted model with your own API key, or
  fully offline on local models through Ollama.

| | |
|---|---|
| ![Launcher on a host page](docs/img/01-launcher.png) | The widget sits on any page and opens on click. |
| ![Choosing a product range](docs/img/03-ranges.png) | The visitor picks a product first, so the search runs against the right manuals. |
| ![Suggested questions](docs/img/05-faq-suggestions.png) | Reviewed FAQs for that product are offered before the model is used. |
| ![An answer with its sources](docs/img/07-sources-expanded.png) | The answer cites the manual and the exact pages. |
| ![A refusal that offers support](docs/img/08-refusal.png) | When the manuals can't support an answer, the visitor is handed to a person. |

## Documents

| Document | What it covers |
|---|---|
| [SETUP.md](SETUP.md) | Architecture, configuration and every setting (the full project README). |
| [QUICKSTART.md](QUICKSTART.md) | Install and first run. |
| [USER_GUIDE.md](USER_GUIDE.md) | Using the chat and the admin console. |
| [PROJECT_MAP.md](PROJECT_MAP.md) | How the code is laid out and how a question flows through it. |
| [docs/it-reviewer-sheet.md](docs/it-reviewer-sheet.md) | Security and data handling, for an IT reviewer. |
| [docs/general-test-20261111.md](docs/general-test-20261111.md) | A test of the general product on a separate install. |
| [docs/v17.3-changes.md](docs/v17.3-changes.md) | Changes in release 17.3, with measured effects. |
| [docs/cleanup-report.md](docs/cleanup-report.md) | A code clean-up review and what changed. |

Links in these documents to source files (`src/...`) point into the private code
and won't open here.
