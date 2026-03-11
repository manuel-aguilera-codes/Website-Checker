'''La idea de este proyecto es crear un programa que pruebe la conectividad de sitios web. Puedes usar los modulos urllib 
y tkinter para crear una interfaz gráfica de usuario (GUI) que permita a los usuarios ingresar una dirección web. 
Después de haber recopilado la dirección web del usuario, puedes pasarla a una función para devolver un código 
de estado HTTP para el sitio web actual mediante la función .getcode() del módulo urllib.
En este ejemplo, simplemente determinamos si el código HTTP es 200. Si lo es, sabemos que
el sitio está funcionando; de lo contrario, informamos al usuario de que no está disponible.'''


import tkinter as tk                  
from tkinter import ttk                
import urllib.request                 
from urllib.error import URLError, HTTPError   
import threading                      
import ssl                            # Para manejar certificados HTTPS
import time                           # Para medir el tiempo de respuesta


_ssl_context = ssl.create_default_context()           # Crea configuración SSL por defecto
_ssl_context.check_hostname = False                    # No verifica que el nombre coincida
_ssl_context.verify_mode = ssl.CERT_NONE               # No verifica el certificado en absoluto

class WebChecker:
    def __init__(self):
        #  Ventana principal
        self.root = tk.Tk()                               # Crea la ventana de la app
        self.root.title("Web Checker PRO")                # Título de la ventana
        self.root.geometry("600x400")                     # Tamaño: 600 ancho x 400 alto
        self.root.configure(bg="#f0f0f0")                 # Color de fondo gris claro
        self.root.resizable(False, False)                 # No se puede cambiar tamaño

        # Título grande 
        title_label = tk.Label(
            self.root,
            text="Verificador de Sitios Web",
            font=("Segoe UI", 20, "bold"),
            bg="#f0f0f0",
            fg="#2c3e50"
        )
        title_label.pack(pady=20)                         # Lo coloca con 20 píxeles arriba/abajo

        # Frame para entrada 
        input_frame = tk.Frame(self.root, bg="#f0f0f0")   # Contenedor invisible
        input_frame.pack(pady=10)

        # Etiqueta "URL:"
        tk.Label(
            input_frame,
            text="URL:",
            font=("Segoe UI", 12),
            bg="#f0f0f0",
            fg="#34495e"
        ).pack(side="left", padx=5)

        # Campo de texto para escribir la URL
        self.url_entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 12),
            width=40,
            relief="solid",
            bd=1
        )
        self.url_entry.pack(side="left", padx=5)
        self.url_entry.insert(0, "https://google.com")    # Texto por defecto

        # Botón
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("DarkBlue.TButton",
                        background="#1d4ed8",
                        foreground="white",
                        font=("Segoe UI", 12, "bold"),
                        padding=10,
                        borderwidth=0)
        
        style.map("DarkBlue.TButton",
                  background=[('active', '#1e40af')],
                  foreground=[('active', 'white')])
        
        self.check_button = ttk.Button(
            input_frame,
            text="Comprobar",
            style="DarkBlue.TButton",
            command=self.start_check
        )
        self.check_button.pack(side="left", padx=10)

        # Etiqueta para el resultado
        self.result_label = tk.Label(
            self.root,
            text="Presiona 'Comprobar' para empezar",
            font=("Segoe UI", 16),
            bg="#f0f0f0",
            fg="#7f8c8d",
            height=3
        )
        self.result_label.pack(pady=30)

        # Icono grande (check o cross)
        self.status_icon = tk.Label(
            self.root,
            text="",
            font=("Segoe UI", 80),
            bg="#f0f0f0"
        )
        self.status_icon.pack()

    # 4. MÉTODO: start_check()
    def start_check(self):
        # Este método se ejecuta cuando pulsas el botón

        # 1. Cambiar estado visual
        self.result_label.config(
            text="Comprobando, por favor espera...",
            fg="#e67e22"          # naranja
        )
        self.status_icon.config(text="BUSCANDO...", fg="#e67e22", font=("Segoe UI", 20, "bold"))

        # 2. Deshabilitar el botón para evitar múltiples clics
        self.check_button.config(state="disabled", text="Comprobando...")

        # 3. Leer la URL
        url = self.url_entry.get().strip()

        # 4. Añadir https:// si falta
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        # 5. Quitar barra final
        if url.endswith("/"):
            url = url[:-1]

        # 6. Lanzar el hilo secundario
        thread = threading.Thread(          # Crea objeto/instancia de nombre "thread" y tipo "hilo"
            target=self.check_website,     # función que se ejecuta en segundo plano
            args=(url,),                   # parámetro: la URL (tupla con coma)
            daemon=True                    # muere si la app cierra
        )
        thread.start()                     # Aplica el método start() al objeto "thread"

    # 5. MÉTODO: check_website()
    def check_website(self, url):
        start_time = time.time()           # Para medir cuánto tardó

        try:
            # Crear petición con cabecera (muchos sitios bloquean sin esto)
            request = urllib.request.Request(
                url,
                headers={'User-Agent': 'Mozilla/5.0 (WebChecker PRO)'}
            )

            # Hacer la petición real
            with urllib.request.urlopen(
                request,
                timeout=10,                # máximo 10 segundos
                context=_ssl_context       # usar nuestro SSL relajado
            ) as response:
                code = response.getcode()                 # 200, 301, etc.
                end_time = time.time()
                response_time = round((end_time - start_time) * 1000, 2)

                # ÉXITO
                self.update_result(
                    success=True,
                    message=f"Online - {code} OK",
                    response_time=f"{response_time} ms"
                )

        except HTTPError as e:
            # El servidor respondió pero con error (404, 500, etc.)
            end_time = time.time()
            response_time = round((end_time - start_time) * 1000, 2)
            self.update_result(
                success=False,
                message=f"Offline - {e.code} {e.reason}",
                response_time=f"{response_time} ms"
            )

        except URLError as e:
            # Errores de conexión: sin internet, dominio no existe, timeout
            reason = str(e.reason).lower()
            if "name or service not known" in reason:
                msg = "Dominio no existe"
            elif "timed out" in reason:
                msg = "Timeout - No responde"
            else:
                msg = "Sin conexión a internet"
            self.update_result(success=False, message=msg, response_time="—")

        except Exception as e:
            # Cualquier otro error inesperado
            self.update_result(
                success=False,
                message=f"Error inesperado: {type(e).__name__}",
                response_time="—"
            )

        finally:
            # SIEMPRE se ejecuta (éxito o error)
            self.root.after(0, self._enable_button)

    # 6. Actualizar GUI desde otro hilo 
    def update_result(self, success, message, response_time):
        self.root.after(0, self._update_gui, success, message, response_time)

    def _update_gui(self, success, message, response_time):
        if success:
            self.result_label.config(
                text=f"{message}\nTiempo de respuesta: {response_time}",
                fg="#27ae60"      # verde
            )
            self.status_icon.config(text="ONLINE", fg="#27ae60", font=("Segoe UI", 30, "bold"))
        else:
            self.result_label.config(
                text=f"{message}\nTiempo de respuesta: {response_time}",
                fg="#c0392b"      # rojo
            )
            self.status_icon.config(text="OFFLINE", fg="#c0392b", font=("Segoe UI", 30, "bold"))

    def _enable_button(self):
        self.check_button.config(state="normal", text="Comprobar")

    # 7. Ejecutar la app
    def run(self):
        self.root.mainloop()       # Bucle infinito que mantiene la ventana viva

#  8. ARRANCAR 
if __name__ == "__main__":
    app = WebChecker()
    app.run()