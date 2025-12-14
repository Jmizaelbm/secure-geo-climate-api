Proyecto Final: API Segura para Dashboard Geo-Climático

Descripción

Este proyecto implementa una solución tipo “Dashboard Geo-Climático” con enfoque prioritario en ciberseguridad. Consta de:

•Backend (api.py): API RESTful en Flask para gestionar ubicaciones favoritas (ciudades) con endpoints protegidos por autenticación basada en Bearer Token.

•Frontend (cliente.py): Cliente CLI que realiza login, gestiona el token en memoria y consume de forma segura la API protegida, además de consultar el clima en OpenWeatherMap usando una API Key cargada desde variables de entorno.

Enfoque de Seguridad Implementado
1.Autenticación y Autorización por Token

•Se implementa POST /login para autenticación.
•Los endpoints de ubicaciones requieren la cabecera:

Authorization: Bearer 

2.Gestión Segura de Secretos

•La API Key de OpenWeatherMap NO está quemada en el código.
•Se carga desde un archivo .env (variable de entorno OPENWEATHER_API_KEY).

3.Validación de Entradas (Mitigación de Inyecciones / Entradas Maliciosas)

•En POST /locations se valida que:
•“city” exista, sea string y no esté vacía
•longitud máxima de 50 caracteres

4.Manejo de Errores y Respuestas Controladas

•401 Unauthorized: cuando falta token o el token es inválido.
•404 Not Found: cuando se intenta eliminar un ID inexistente.
•400 Bad Request: cuando el cuerpo no es JSON o la entrada es inválida.

Requisitos
•Python 3.x
•Paquetes:
•Flask
•requests
•python-dotenv

Instalación
1.Crear carpeta del proyecto y entrar

•Colocar api.py y cliente.py en la misma carpeta.

2.Crear y activar entorno virtual

•macOS/Linux:
python3 -m venv venv
source venv/bin/activate

3.Instalar dependencias
pip install flask requests python-dotenv
4.Configurar secretos (OpenWeatherMap)

•Crear un archivo .env en la raíz del proyecto con:
OPENWEATHER_API_KEY=TU_API_KEY

Ejecución
1.Iniciar el backend (API)

•En una terminal, dentro de la carpeta del proyecto:
python api.py
•La API se ejecuta en:
http://127.0.0.1:5000

2.Iniciar el cliente (CLI)

•En otra terminal (o en la misma, en otra pestaña), dentro de la carpeta:
python cliente.py

Uso del Cliente
1.Login

•Al iniciar, el cliente solicita usuario y contraseña.
•Credenciales del proyecto:
Usuario: admin
Contraseña: secret
•Si son correctas, el cliente guarda el token en memoria (no se imprime por seguridad).

2.Menú principal

•Ver ubicaciones favoritas (GET /locations)
•Añadir una ubicación favorita (POST /locations)
•Ver el clima de las ubicaciones favoritas (OpenWeatherMap)
•Eliminar una ubicación favorita (DELETE /locations/)
•Salir

Documentación de la API

Base URL: http://127.0.0.1:5000
1.POST /login

•Descripción: Autentica al usuario y devuelve un token.
•Body (JSON):
{“username”:“admin”,“password”:“secret”}
•Respuestas:
200 OK:
{“token”:”…”}
401 Unauthorized:
{“error”:“Unauthorized”}

2.GET /locations (Protegido)

•Descripción: Devuelve la lista de ubicaciones favoritas.
•Header requerido:
Authorization: Bearer 
•Respuestas:
200 OK:
{“locations”:[{“id”:1,“city”:“Madrid”}]}
401 Unauthorized:
{“error”:“Missing or invalid Authorization header”} o {“error”:“Invalid token”}

3.POST /locations (Protegido)

•Descripción: Añade una nueva ubicación favorita.
•Header requerido:
Authorization: Bearer 
•Body (JSON):
{“city”:“Madrid”}
•Validación:
•city no vacía
•city tipo string
•longitud <= 50
•Respuestas:
201 Created:
{“location”:{“id”:1,“city”:“Madrid”}}
400 Bad Request:
{“error”:”…”}
401 Unauthorized:
{“error”:”…”}

4.DELETE /locations/ (Protegido)

•Descripción: Elimina una ubicación por ID.
•Header requerido:
Authorization: Bearer 
•Respuestas:
200 OK:
{“result”:true}
404 Not Found:
{“error”:“Not found”}
401 Unauthorized:
{“error”:”…”}
