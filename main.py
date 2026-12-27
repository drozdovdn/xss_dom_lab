from postcard import create_app

# Учебная версия с DOM XSS. Исправленная версия запускается через safe.py.
app = create_app(protected=False)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)
