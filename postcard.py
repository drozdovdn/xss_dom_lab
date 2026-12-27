import secrets

from flask import Flask, make_response, render_template, request


def create_app(*, protected: bool) -> Flask:
    """Создаёт стенд с режимом вывода, заданным при запуске процесса."""
    app = Flask(__name__)

    @app.get("/")
    def index():
        nonce = secrets.token_urlsafe(24)
        if not protected and request.args.get("view") == "card":
            return card_preview(nonce)

        response = make_response(render_template("index.html", protected=protected, nonce=nonce))
        response.headers["Cache-Control"] = "no-store"
        # Редактор загружает ресурсы со своего адреса. Форму обрабатывает
        # JavaScript, поэтому браузеру запрещена обычная отправка формы.
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'none'; "
            f"script-src 'nonce-{nonce}'"
        )
        if protected:
            response.headers["Content-Security-Policy"] += "; frame-src 'none'"
        return response

    return app


def card_preview(nonce: str):
    """Формирует содержимое изолированного предпросмотра учебной версии."""
    response = make_response(render_template("card.html", nonce=nonce))
    # Сохраняем изоляцию и при открытии предпросмотра вне редактора.
    response.headers["Content-Security-Policy"] = (
        "sandbox allow-scripts; default-src 'none'; "
        f"script-src 'unsafe-inline'; style-src 'nonce-{nonce}'; "
        "base-uri 'none'; form-action 'none'; frame-ancestors 'self'"
    )
    response.headers["Cache-Control"] = "no-store"
    return response
