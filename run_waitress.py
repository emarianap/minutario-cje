from waitress import serve
from your_project_name.wsgi import application  # pon el nombre real de tu proyecto

if __name__ == "__main__":
    serve(application, host="0.0.0.0", port=8000, threads=8)