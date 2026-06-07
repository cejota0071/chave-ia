import http.server
import socketserver
import os
import sys
from pathlib import Path


def main():
    # args: [port] [root]
    # root padrão: chave-ia/frontend (para permitir /app/*)
    port = int(sys.argv[1]) if len(sys.argv) >= 2 else 3000
    root_dir = Path(sys.argv[2]) if len(sys.argv) >= 3 else Path(__file__).parent / "frontend"

    root_dir = root_dir.resolve()
    if not root_dir.exists():
        raise SystemExit(f"Directory not found: {root_dir}")

    public_dir = (root_dir / "public").resolve()
    app_dir = (root_dir / "app").resolve()

    class Handler(http.server.SimpleHTTPRequestHandler):
        # Serve SOMENTE um subconjunto do front:
        # - public/**
        # - app/app_v1_7_1.html
        # - app/config.js
        # - app/assets/**
        def translate_path(self, path):
            rel_path = path.split('?', 1)[0].split('#', 1)[0].lstrip('/')

            # / -> public/index.html (SimpleHTTPRequestHandler já faz isso quando html=True,
            # mas mantemos explícito e controlado)
            if rel_path == "":
                return str((public_dir / "index.html").resolve())

            allowed = False
            resolved = None

            # public/**
            if rel_path.startswith('public/'):
                resolved = (root_dir / rel_path).resolve()
                allowed = str(resolved).startswith(str(public_dir))

            # assets referenciados como /assets/... dentro do app
            elif rel_path.startswith('assets/'):
                # não existe assets em public; normalmente o app usa /app/assets
                # então bloqueamos (segurança).
                allowed = False

            # app/app_v1_7_1.html
            elif rel_path == 'app/app_v1_7_1.html':
                resolved = (root_dir / rel_path).resolve()
                allowed = str(resolved).startswith(str(app_dir))

            # app/config.js
            elif rel_path == 'app/config.js':
                resolved = (root_dir / rel_path).resolve()
                allowed = str(resolved).startswith(str(app_dir))

            # app/assets/**
            elif rel_path.startswith('app/assets/'):
                resolved = (root_dir / rel_path).resolve()
                allowed = str(resolved).startswith(str(app_dir))

            if allowed and resolved is not None:
                return str(resolved)

            # bloqueia: tenta retornar arquivo inexistente para dar 404 limpo
            return str((public_dir / "__blocked__.txt").resolve())

    with socketserver.TCPServer(("0.0.0.0", port), Handler) as httpd:



        print(f"Serving static files from: {root_dir}")
        print(f"URL: http://localhost:{port}/")
        httpd.serve_forever()


if __name__ == "__main__":
    main()

