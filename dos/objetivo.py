# ============================================================
#  OBJETIVO DE LA PRUEBA  -  edita esta linea y listo
# ============================================================
#
#  Pon aqui la direccion del sitio del laboratorio que vas a probar.
#  Por defecto es el servicio Flask del laboratorio (serve.py) en el puerto
#  5000: es el objetivo documentado en el README y en el informe, y el que
#  el monitor (monitor.py) mide. Manten el MISMO puerto aqui y en el servicio
#  que levantes, para que el ataque y la medicion apunten al mismo sitio.
#
#  Ejemplos:
#       OBJETIVO = "http://127.0.0.1:5000"        (lab Flask - serve.py, por defecto)
#       OBJETIVO = "http://127.0.0.1:8000"        (pagina web - pagina/servidor.py)
#       OBJETIVO = "http://192.168.0.17:8080"     (la laptop del profe)
#
#  Recuerda: solo se permiten objetivos de laboratorio (localhost o
#  IP privada 10.x / 172.16-31.x / 192.168.x). Un sitio publico se rechaza.
#
#  Las herramientas (slowloris_lab.py y demo_automatica.py) leen este valor
#  automaticamente, asi no tienes que escribir --url en la terminal.
#  Tambien puedes usar la variable de entorno OBJETIVO, que tiene prioridad:
#       PowerShell:   $env:OBJETIVO = "http://127.0.0.1:5000"

OBJETIVO = "http://127.0.0.1:8000"
