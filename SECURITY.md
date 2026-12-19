# Security Policy

## Supported versions

Only the latest commit on `main` receives fixes. There are no parallel
maintained release branches.

## Reporting a vulnerability

Please report vulnerabilities privately through this repository's
**Security** tab ("Report a vulnerability"), not in a public issue. This is
a single-maintainer project with no formal SLA, but reports are read
promptly and anything credible should get a fix or a reply within a few
days.

## Known, accepted limitations

These are documented design trade-offs, not vulnerabilities. The full list
is under "Known limitations" in [README.md](README.md).

- **The admin console and its API are meant to stay off the public
  internet.** Only `/widget/*` and `/health` answer callers outside the
  local network, unless `ADMIN_ALLOWED_IPS` opens the rest (sign-in is still
  required then). See `_PUBLIC_PREFIXES` and `_restrict_private_surface` in
  `src/main.py`. Anything else becoming reachable from outside is a real
  vulnerability: please report it.
- **`/source_file` and `/figure` trust direct callers.** A caller that
  comes through a proxy or tunnel needs a widget member token; a caller
  that reaches the server directly does not. A server listening on a public
  address would serve any retained document by filename. Documents marked
  internal (or matched by `EXCLUDED_SOURCES`) are never served.
- **Single tenant.** One document collection, one FAQ and one configuration
  per running instance; customers sharing one install are not isolated
  from each other.
- **First-run setup is unauthenticated** until the owner account exists.
  Over the network it needs `BOOTSTRAP_TOKEN`. Create the owner account
  before the host is reachable (see [STAGING.md](STAGING.md)).

## Scope

In scope: the FastAPI backend (`src/main.py`, `src/routes_*.py` and the
modules they use), the admin console (`src/admin.html`) and the embeddable
widget (`src/widget/groundedops-widget.js` and its WordPress plugin).

Out of scope: vulnerabilities in third-party dependencies (chromadb,
sentence-transformers, FastAPI and so on). Please report those upstream;
`.github/dependabot.yml` tracks version updates here.
