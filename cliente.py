import os
import getpass
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://127.0.0.1:5000"
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")


def api_session():
    s = requests.Session()
    s.trust_env = False  # evita proxies del sistema
    return s


def login(session):
    print("\n=== Login ===")
    username = input("Usuario: ").strip()
    password = getpass.getpass("Contraseña: ").strip()

    try:
        r = session.post(
            f"{BASE_URL}/login",
            json={"username": username, "password": password},
            timeout=10
        )
    except requests.RequestException:
        print("Error: no se pudo conectar a la API.")
        return None

    if r.status_code == 200:
        token = (r.json() or {}).get("token")
        if token:
            print("Login exitoso.")
            return token
        print("Error: la API respondió sin token.")
        return None

    if r.status_code == 401:
        print("Credenciales incorrectas.")
        return None

    print(f"Error inesperado: {r.status_code} - {r.text}")
    return None


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def ver_ubicaciones(session, token):
    try:
        r = session.get(f"{BASE_URL}/locations", headers=auth_headers(token), timeout=10)
    except requests.RequestException:
        print("Error: no se pudo conectar a la API.")
        return

    if r.status_code == 200:
        locations = (r.json() or {}).get("locations", [])
        if not locations:
            print("No hay ubicaciones guardadas.")
            return
        print("\nUbicaciones favoritas:")
        for loc in locations:
            print(f"- ID {loc['id']}: {loc['city']}")
        return

    if r.status_code == 401:
        print("No autorizado (token inválido o expirado).")
        return

    print(f"Error: {r.status_code} - {r.text}")


def ver_clima(session, token):
    try:
        r = session.get(
            f"{BASE_URL}/locations",
            headers=auth_headers(token),
            timeout=10
        )
    except requests.RequestException:
        print("Error: no se pudo conectar a la API.")
        return

    if r.status_code != 200:
        print("No se pudieron obtener las ubicaciones.")
        return

    locations = (r.json() or {}).get("locations", [])
    if not locations:
        print("No hay ubicaciones para consultar el clima.")
        return

    print("\nClima actual:")
    for loc in locations:
        city = loc["city"]
        try:
            w = session.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={
                    "q": city,
                    "appid": OPENWEATHER_API_KEY,
                    "units": "metric",
                    "lang": "es"
                },
                timeout=10
            )
        except requests.RequestException:
            print(f"- {city}: error al consultar clima")
            continue

        if w.status_code == 200:
            data = w.json()
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            print(f"- {city}: {temp}°C, {desc}")
        else:
            print(f"- {city}: clima no disponible")


def agregar_ubicacion(session, token):
    city = input("Ciudad a agregar: ").strip()

    try:
        r = session.post(
            f"{BASE_URL}/locations",
            headers=auth_headers(token),
            json={"city": city},
            timeout=10
        )
    except requests.RequestException:
        print("Error: no se pudo conectar a la API.")
        return

    if r.status_code == 201:
        loc = (r.json() or {}).get("location", {})
        print(f"Ubicación creada: ID {loc.get('id')} - {loc.get('city')}")
        return

    if r.status_code == 400:
        print(f"Entrada inválida: {r.text}")
        return

    if r.status_code == 401:
        print("No autorizado (token inválido o expirado).")
        return

    print(f"Error: {r.status_code} - {r.text}")


def eliminar_ubicacion(session, token):
    raw = input("ID a eliminar: ").strip()
    if not raw.isdigit():
        print("ID inválido (debe ser número).")
        return

    location_id = int(raw)

    try:
        r = session.delete(
            f"{BASE_URL}/locations/{location_id}",
            headers=auth_headers(token),
            timeout=10
        )
    except requests.RequestException:
        print("Error: no se pudo conectar a la API.")
        return

    if r.status_code == 200:
        print("Ubicación eliminada.")
        return

    if r.status_code == 404:
        print("No existe una ubicación con ese ID.")
        return

    if r.status_code == 401:
        print("No autorizado (token inválido o expirado).")
        return

    print(f"Error: {r.status_code} - {r.text}")


def menu_loop(session, token):
    while True:
        print("\n=== Menú Principal ===")
        print("1) Ver ubicaciones favoritas")
        print("2) Añadir una ubicación favorita")
        print("3) Ver el clima de las ubicaciones favoritas")
        print("4) Eliminar una ubicación favorita")
        print("5) Salir")

        op = input("Elige una opción: ").strip()

        if op == "1":
            ver_ubicaciones(session, token)
        elif op == "2":
            agregar_ubicacion(session, token)
        elif op == "3":
            ver_clima(session, token)
        elif op == "4":
            eliminar_ubicacion(session, token)
        elif op == "5":
            print("Saliendo...")
            break
        else:
            print("Opción inválida.")

def main():
    if not OPENWEATHER_API_KEY:
        print("Error: OPENWEATHER_API_KEY no está configurada en .env")
        return

    session = api_session()
    token = login(session)
    if not token:
        return

    print("Token guardado en memoria (no se muestra por seguridad).")
    menu_loop(session, token)


if __name__ == "__main__":
    main()
