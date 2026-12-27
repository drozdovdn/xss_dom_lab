from postcard import create_app

# Исправленная версия на отдельном порту для проверки тех же открыток.
app = create_app(protected=True)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5051, debug=False, use_reloader=False)
