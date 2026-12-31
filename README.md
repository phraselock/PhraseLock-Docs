# PhraseLock-Docs

Builds the website with the documentation of PhraseLock: https://docs.phraselock.com/

**The texts are not written here.** They are in [PhraseLock-Bridge](https://github.com/phraselock/PhraseLock-Bridge) and [PhraseLock-Admin](https://github.com/phraselock/PhraseLock-Admin); change them there. `fetch.py` copies them when the website is built.

## What is where

| File | Purpose |
|---|---|
| `content/index.md` | start page, the only text of this repository |
| `zensical.toml` | menu, look, address |
| `fetch.py` | copies the texts to `content/bridge` and `content/admin`, adapts links and lists in the copies |
| `requirements.txt` | the website generator [Zensical](https://zensical.org) and its packages, with fixed versions |
| `content/vendor/mermaid` | program that draws the diagrams, so that no other server is asked for it |
| `.github/workflows/docs.yml` | builds and publishes the website |

## When the website changes

After a push to this repository and every night. At once: **Actions > Documentation > Run workflow**. GitHub stops the nightly run when this repository has had no commit for 60 days, it can be enabled again on the same page.

## Adding a page

1. Write the `.md` file in PhraseLock-Bridge or PhraseLock-Admin.
2. Add it to `SOURCES` in `fetch.py`, and to `nav` in `zensical.toml`.

## Looking at it on your own computer

The folders of PhraseLock-Bridge and PhraseLock-Admin have to be next to this one. Python 3.11 or later:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
python3 fetch.py ..
.venv/bin/zensical build --clean
python3 -m http.server 8010 --bind 127.0.0.1 --directory site
```

Then open http://localhost:8010.

## License

MIT, see [LICENSE](LICENSE). Mermaid: MIT, see `content/vendor/mermaid/LICENSE`.
