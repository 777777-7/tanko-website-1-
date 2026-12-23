"""Private preview of the Workshop look on the REAL pages: serves docs/ unchanged and adds theme.css to each page on the fly.
Run: python preview.py [port]   then open http://127.0.0.1:8098/   (local only, never published)"""
import http.server, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'docs'))
FONT = '<link href="https://fonts.googleapis.com/css2?family=Sofia+Sans+Extra+Condensed:wght@700;800&family=Sofia+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">'
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def translate_path(self, p):
        p = urllib.parse.unquote(p.split('?')[0].split('#')[0])
        root, p = (HERE, p[5:]) if p.startswith('/__ws/') else (DOCS, p)
        f = os.path.normpath(os.path.join(root, p.lstrip('/')))
        return f if f.startswith(root) else root
    def do_GET(self):
        f = self.translate_path(self.path)
        if os.path.isdir(f): f = os.path.join(f, 'index.html')
        plain = 'plain=1' in self.path   # ?plain=1 shows the page as it is live today, for before/after checks
        if f.endswith('.html') and os.path.isfile(f) and f.startswith(DOCS):
            h = open(f, encoding='utf8').read()
            h = re.sub(r'<script[^>]*(analytics|googletagmanager|gtag)[^>]*>[\s\S]*?</script>', '', h)   # no fake visits in the statistics
            h = (h if plain else h.replace('</head>', FONT + '<link rel="stylesheet" href="/__ws/theme.css"></head>', 1)).encode('utf8')
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(h))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(h)
        else: super().do_GET()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8098), H).serve_forever()
