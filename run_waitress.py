from waitress import serve
from sistemacje.wsgi import application

serve(application, host='0.0.0.0', port=8001, threads=8)