import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw, ImageFont
import os
import subprocess
import sys


class GeneradorRecibos:

    def __init__(self, root):
        self.root = root
        self.root.title("Impresor Vertical - Santa María")
        self.root.geometry("500x820")

        # =================================================
        # CAMPOS DE LA INTERFAZ
        # =================================================
        tk.Label(root, text="Día:", font=("Arial", 10, "bold")).pack(pady=2)
        self.entry_dia = tk.Entry(root, width=15, justify="center")
        self.entry_dia.pack()

        tk.Label(root, text="Mes:", font=("Arial", 10, "bold")).pack(pady=2)
        self.entry_mes = tk.Entry(root, width=25, justify="center")
        self.entry_mes.pack()

        tk.Label(root, text="Año:", font=("Arial", 10, "bold")).pack(pady=2)
        self.entry_anio = tk.Entry(root, width=15, justify="center")
        self.entry_anio.pack()

        tk.Label(
            root, text="Paraje / Domicilio:", font=("Arial", 10, "bold")
        ).pack(pady=5)
        self.entry_lugar = tk.Entry(root, width=45)
        self.entry_lugar.pack()

        tk.Label(
            root, text="Asunto / Actividad:", font=("Arial", 10, "bold")
        ).pack(pady=5)
        self.entry_asunto = tk.Entry(root, width=45)
        self.entry_asunto.pack()

        tk.Label(
            root, text="Lista de Asistentes:", font=("Arial", 10, "bold")
        ).pack(pady=5)
        self.text_asistentes = tk.Text(root, height=12, width=45)
        self.text_asistentes.pack()

        # =================================================
        # BOTÓN DE ACCIÓN
        # =================================================
        self.btn_generar = tk.Button(
            root,
            text="🖨️ GENERAR RECIBOS",
            command=self.procesar,
            bg="#3498db",
            fg="white",
            height=2,
            font=("Arial", 11, "bold"),
        )
        self.btn_generar.pack(pady=15)

    def obtener_ruta_base(self):
        if getattr(sys, "frozen", False):
            return os.path.dirname(sys.executable)
        return os.path.dirname(os.path.abspath(__file__))

    def obtener_mes(self, entrada):
        meses = {
            "1": "ENERO",
            "01": "ENERO",
            "2": "FEBRERO",
            "02": "FEBRERO",
            "3": "MARZO",
            "03": "MARZO",
            "4": "ABRIL",
            "04": "ABRIL",
            "5": "MAYO",
            "05": "MAYO",
            "6": "JUNIO",
            "06": "JUNIO",
            "7": "JULIO",
            "07": "JULIO",
            "8": "AGOSTO",
            "08": "AGOSTO",
            "9": "SEPTIEMBRE",
            "09": "SEPTIEMBRE",
            "10": "OCTUBRE",
            "11": "NOVIEMBRE",
            "12": "DICIEMBRE",
        }
        return meses.get(entrada.strip(), entrada.upper())

    def obtener_fuente(self, tamano):
        rutas = [
            "arial.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        for ruta in rutas:
            if os.path.exists(ruta):
                return ImageFont.truetype(ruta, tamano)
        return ImageFont.load_default()

    # =====================================================
    # TEXTO VERTICAL ALINEADO AL DERECHO
    # =====================================================
    def dibujar_vertical(self, imagen, texto, x, y, fuente):
        texto = texto.upper()
        bbox = fuente.getbbox(texto)
        ancho = bbox[2] - bbox[0]
        alto = bbox[3] - bbox[1]

        # Canvas transparente para construir la palabra
        temp = Image.new("RGBA", (ancho + 60, alto + 60), (255, 255, 255, 0))
        draw = ImageDraw.Draw(temp)
        draw.text((30, 30), texto, font=fuente, fill="black")

        # Rotación a -90 para que lea de izquierda a derecha en vertical
        rotado = temp.rotate(-90, expand=True)

        imagen.paste(rotado, (x, y), rotado)

    # =====================================================
    # PROCESAMIENTO Y DIBUJO SIN IMAGEN DE FONDO
    # =====================================================
    def procesar(self):
        dia = self.entry_dia.get().upper()
        mes = self.obtener_mes(self.entry_mes.get())
        anio = self.entry_anio.get().upper()
        lugar = self.entry_lugar.get().upper()
        asunto = self.entry_asunto.get().upper()

        nombres = [
            n.strip().upper()
            for n in self.text_asistentes.get("1.0", tk.END).splitlines()
            if n.strip()
        ]

        if not nombres:
            return messagebox.showerror("Error", "Agrega nombres.")

        base = self.obtener_ruta_base()
        salida_dir = os.path.join(base, "RECIBOS_VERTICAL")

        if not os.path.exists(salida_dir):
            os.makedirs(salida_dir)

        try:
            # Fuentes estilizadas y legibles para las líneas
            fuente_nombre = self.obtener_fuente(24)
            fuente_datos = self.obtener_fuente(18)
            contador = 0

            for nombre in nombres:
                # =================================================================
                # CAMBIO: Se removió la carga del jpg. Ahora se genera un lienzo 
                # totalmente transparente con las medidas exactas (1600x650) ya rotado.
                # =================================================================
                hoja = Image.new("RGBA", (650, 1600), (255, 255, 255, 0))

                # =================================================================
                # AJUSTE FIJO DE COORDENADAS (SIN ALTERACIONES)
                # =================================================================

                # Línea de NOMBRE
                self.dibujar_vertical(hoja, nombre, 380, 180, fuente_nombre)

                # Línea de DOMICILIO
                self.dibujar_vertical(hoja, lugar, 330, 180, fuente_datos)

                # Línea de LUGAR DE FAENA
                self.dibujar_vertical(hoja, asunto, 279, 230, fuente_datos)

                # Renglón de Fecha: SANTA MARÍA AHUACATITLÁN A [DÍA] DE [MES] AÑO 20[AÑO]
                self.dibujar_vertical(hoja, dia, 229, 415, fuente_datos)
                self.dibujar_vertical(hoja, mes, 229, 620, fuente_datos)

                # Recortar el año a 2 dígitos por si escriben "2026"
                anio_corto = anio[-2:] if len(anio) >= 2 else anio
                self.dibujar_vertical(hoja, anio_corto, 229, 915 
                                      , fuente_datos)

                # =================================================================
                # GUARDADO DIRECTO EN PNG
                # =================================================================
                contador += 1
                ruta = os.path.join(salida_dir, f"Recibo_{contador}.png")
                hoja.save(ruta, "PNG")

            messagebox.showinfo("Éxito", f"Se generaron {contador} recibos limpios.")

            if sys.platform == "win32":
                os.startfile(salida_dir)
            else:
                subprocess.Popen(["xdg-open", salida_dir])

        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = GeneradorRecibos(root)
    root.mainloop()