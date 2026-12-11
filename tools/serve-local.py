"""Serveur local pour tester le site sur votre ordinateur (jamais utilise en ligne).

    python tools/serve-local.py        puis ouvrir http://localhost:8765

Pourquoi ce petit serveur ? La politique de securite (CSP) de index.html n'autorise
que les fichiers servis par https://hopebudsclub.github.io/. Ce serveur la reecrit
a la volee, ici seulement, pour qu'elle autorise les memes fichiers servis par
l'ordinateur (localhost / 127.0.0.1). Le site en ligne n'a ainsi aucune exception
« localhost » dans sa CSP. Les pages ne sont jamais mises en cache, pour toujours
voir la derniere version.
"""
import http.server
import os
import re
import sys
from urllib.parse import unquote, urlsplit

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://hopebudsclub.github.io/'
CSP_RE = re.compile(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")')


def local_csp(match):
    """Chaque source https://hopebudsclub.github.io/CHEMIN devient la meme sur localhost et 127.0.0.1."""
    def swap(src):
        path = src.group(0)[len(SITE):]
        return ' '.join('http://%s:%d/%s' % (host, PORT, path) for host in ('localhost', '127.0.0.1'))
    return match.group(1) + re.sub(re.escape(SITE) + r'[^\s;]*', swap, match.group(2)) + match.group(3)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_GET(self):
        # Every page of the site (index.html at the root or in a folder, or any .html file) gets its CSP adapted
        path = os.path.normpath(os.path.join(ROOT, unquote(urlsplit(self.path).path).lstrip('/')))
        if not path.startswith(ROOT):
            return self.send_error(404)
        if os.path.isdir(path):
            if not urlsplit(self.path).path.endswith('/'):
                return super().do_GET()  # lets the standard handler redirect /folder to /folder/
            path = os.path.join(path, 'index.html')
        if not (path.endswith('.html') and os.path.isfile(path)):
            return super().do_GET()
        with open(path, encoding='utf-8') as f:
            html, found = CSP_RE.subn(local_csp, f.read(), count=1)
        if found != 1:
            return self.send_error(500, 'CSP introuvable dans ' + os.path.relpath(path, ROOT))
        body = html.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    with http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler) as server:
        print('Site local : http://localhost:%d  (Ctrl+C pour arreter)' % PORT, flush=True)
        server.serve_forever()
