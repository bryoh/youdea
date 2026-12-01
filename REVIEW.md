# Review of the recent commits

Reviewed `848b006` (rsa 4.0 → 4.7) and `1509190` (httplib2 0.18.0 → 0.19.0), including their merged dependency changes. Neither commit changes application code. No application regression was identified specifically in these two version bumps. The repository had no meaningful automated tests with which to verify runtime compatibility.

The following problems were present in the resulting checkout and prevented a reliable local setup:

1. **Conflicting runtime dependencies.** The root requirements pinned `botocore==1.14.9` alongside `urllib3==1.26.5`, although that botocore release requires `urllib3<1.26`. A current dependency resolver cannot install that combination. The root and `app/requirements.txt` also disagreed, with the latter leaving CodeRed unpinned. The update replaces these with a single resolved dependency tree and forwarding requirements files.
2. **Obsolete Python and framework configuration.** Python 3.7/3.8, Django 2.2, Wagtail 2.8, removed Wagtail imports and old third-party extensions prevented running on the available Python 3.12. Production settings also accessed analytics variables unconditionally. The update moves to Python 3.12, Django 5.2, Wagtail 7.0 and CRX 6, with self-contained development settings.
3. **Broken startup and setup instructions.** The startup script generated migrations, created a hard-coded administrator and did not provide a valid Gunicorn invocation on its own. The app README referenced requirements in the wrong location and a mandatory asset build. Startup now applies committed migrations, account creation is explicit, and the root README documents verified commands.
4. **Frontend failures and shared state.** `audio.js` assumed every page had audio and at least one episode, relied on CDN libraries and tried to autoplay. Page classes appended to shared CMS block lists, duplicating episode registration. The update scopes players per playlist, handles playback failures, uses native browser controls and copies block registries.

The migration history was retained. Fresh migrations exposed a missing homepage locale, which is now supplied when the historical Page model has a locale field. Tests cover fresh installation, episode serialization, public pages, forms, authenticated CMS access, browser publishing and audio playback.

The CMS upgrade follows the supported combination documented in the [CRX 6 release notes](https://docs.coderedcorp.com/wagtail-crx/releases/v6.0.0.html). Verification of a restored production database remains necessary before upgrading a deployed site; no production database was supplied with this repository.

Verification: all 29 tests pass (8 unit, 17 integration and 4 Chromium browser tests). Maintained application Python code has 98% coverage, excluding generated migrations. Django system checks, the missing-migration check, dependency consistency, Docker build and container HTTP smoke checks also pass.
