# victoriavonberg.com

Personal site for Victoria von Berg — licensed psychotherapist, Fifth Avenue, New York.
Plain HTML/CSS, hosted on GitHub Pages.

## Edit
Copy and shared header/footer live in `build.py`. After editing, regenerate the pages:

    python3 build.py .

Styles are in `style.css`; photos in `assets/`.

Page addresses have no `.html`: `services.html` is served at `/services` (GitHub Pages does this).
Each service has its own page in `services/`, for example `/services/telehealth`.
To browse a copy on a plain file server, build it with `python3 build.py out --html-links`.

## Status: preview
The site is currently served at the github.io URL and is hidden from search engines
(`noindex` meta + `robots.txt`). To go live on victoriavonberg.com:

1. In `build.py` set `ROBOTS = ""`, run `python3 build.py .`, delete `robots.txt`.
2. Add a `CNAME` file containing `victoriavonberg.com`.
3. Cloudflare DNS: `CNAME @ -> yuxt.github.io` and `CNAME www -> yuxt.github.io`
   (DNS only / grey cloud until GitHub issues the certificate).
4. Repo Settings → Pages → custom domain `victoriavonberg.com`, tick Enforce HTTPS.

The contact form posts to a Google Apps Script web app (source in `form/`), which emails care@victoriavonberg.com.
Its address is `FORM_URL` in `build.py`; while that is empty, the form opens the visitor's email app instead.
