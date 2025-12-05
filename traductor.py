import cv2
import pytesseract
from googletrans import Translator
from gtts import gTTS
from playsound import playsound
import os
import threading  
import customtkinter as ctk
from PIL import Image


RUTA_TESSERACT = r'C:/Tesseract-OCR/tesseract.exe'
pytesseract.pytesseract.tesseract_cmd = RUTA_TESSERACT

IDIOMAS_OCR = 'eng+spa'

# 3. TEMA DE LA INTERFAZ
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class TraductorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración de la ventana principal
        self.title("Traductor AR - Proyecto Final")
        self.geometry("950x850")


        self.traductor = Translator()
        self.cap = cv2.VideoCapture(0)


        self.cuadro_tamano = 60




        self.label_titulo = ctk.CTkLabel(self, text=f"Lector: {IDIOMAS_OCR} ➡ Traductor: Español",
                                         font=("Roboto", 20, "bold"))
        self.label_titulo.pack(pady=10)

        self.idioma_objetivo = None  # si None => comportamiento por defecto
        self.lang_buttons = {}
        frame_controls = ctk.CTkFrame(self)
        frame_controls.pack(fill='x', padx=20, pady=5)

        # fila de botones de idiomas alineada a la izquierda
        frame_lang = ctk.CTkFrame(frame_controls)
        frame_lang.pack(side='left')

        idiomas_disp = [
            ("Inglés", 'en'),
            ("Francés", 'fr'),
            ("Italiano", 'it'),
            ("Portugués", 'pt'),
            ("Alemán", 'de'),
        ]

        def make_onclick(code, btn):
            return lambda: self.seleccionar_idioma(code, btn)

        for nombre, codigo in idiomas_disp:
            btn = ctk.CTkButton(frame_lang, text=nombre, width=100, height=32, fg_color="#3b82f6")
            btn.configure(command=make_onclick(codigo, btn))
            btn.pack(side="left", padx=6)
            self.lang_buttons[codigo] = btn


        self.btn_traducir = ctk.CTkButton(frame_controls, text="📷 TRADUCIR (Tecla 't')",
                                          command=self.realizar_traduccion,
                                          height=42, width=180, font=("Roboto", 14, "bold"), fg_color="#06b6d4")
        self.btn_traducir.pack(side='left', padx=12)


        self.frame_video = ctk.CTkFrame(self, width=640, height=480)
        self.frame_video.pack(pady=10)

        self.video_label = ctk.CTkLabel(self.frame_video, text="")
        self.video_label.pack()



        # 4. Área de Textos
        self.frame_textos = ctk.CTkFrame(self)
        self.frame_textos.pack(fill="both", expand=True, padx=20, pady=20)

        # Columna Izquierda (Texto Detectado)
        self.box_origen = ctk.CTkTextbox(self.frame_textos, font=("Arial", 18))
        self.box_origen.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.box_origen.insert("0.0",
                               "1. Coloca el texto en el cuadro verde.\n2. Asegúrate de que haya buena luz.\n3. Presiona 't'.")

        # Flecha separadora
        self.label_arrow = ctk.CTkLabel(self.frame_textos, text="➡", font=("Arial", 30))
        self.label_arrow.pack(side="left", padx=5)

        # Columna Derecha (Traducción)
        self.box_destino = ctk.CTkTextbox(self.frame_textos, font=("Arial", 18), fg_color="#333333")
        self.box_destino.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.box_destino.insert("0.0", "La traducción aparecerá aquí...")

        # Teclas rápidas
        self.bind('<t>', lambda event: self.realizar_traduccion())
        self.bind('<Escape>', lambda event: self.cerrar_app())

        # Iniciar video
        self.actualizar_video()

    def actualizar_video(self):
        ret, frame = self.cap.read()
        if ret:
            # Convertir color para la interfaz
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Dibujar el cuadro verde
            h, w, _ = frame.shape
            x1, y1 = self.cuadro_tamano, self.cuadro_tamano
            x2, y2 = w - self.cuadro_tamano, h - self.cuadro_tamano
            cv2.rectangle(frame_rgb, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # Mostrar en la etiqueta
            img = Image.fromarray(frame_rgb)
            imgtk = ctk.CTkImage(light_image=img, dark_image=img, size=(640, 480))
            self.video_label.configure(image=imgtk)

            # Guardar datos para la traducción
            self.frame_actual = frame
            self.roi_coords = (x1, y1, x2, y2)

        # Repetir cada 10ms
        # lambda acepta cualquier número de args para evitar advertencias estáticas
        self.after(10, lambda *a: self.actualizar_video())

    def realizar_traduccion(self):
        # Cambiar texto del botón para dar feedback
        self.btn_traducir.configure(text="⏳ Procesando...", state="disabled")
        self.update()

        try:

            x1, y1, x2, y2 = self.roi_coords
            zona = self.frame_actual[y1:y2, x1:x2]


            gris = cv2.cvtColor(zona, cv2.COLOR_BGR2GRAY)
            _, img_binarizada = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)




            # 3. Lectura de Texto (OCR)
            texto_detectado = pytesseract.image_to_string(img_binarizada, lang=IDIOMAS_OCR).strip()

            # Limpiar caja izquierda
            self.box_origen.delete("0.0", "end")

            if texto_detectado:

                self.box_origen.insert("0.0", texto_detectado)


                if getattr(self, 'idioma_objetivo', None):
                    dest = self.idioma_objetivo
                    try:
                        tr = self.traductor.translate(texto_detectado, src='auto', dest=dest)
                        texto_trad = tr.text
                        origen = tr.src
                        self.box_destino.delete("0.0", "end")
                        self.box_destino.insert("0.0", f"({origen}) -> ({dest}) {texto_trad}")

                        # Reproducir audio en el idioma objetivo si gTTS lo soporta
                        threading.Thread(target=self.reproducir_audio, args=(texto_trad, dest)).start()
                    except Exception as e:
                        self.box_destino.delete("0.0", "end")
                        self.box_destino.insert("0.0", f"ERROR TRADUCCIÓN: {e}")

                else:

                    try:
                        traduccion = self.traductor.translate(texto_detectado, src='auto', dest='es')
                        texto_espanol = traduccion.text
                        idioma_detectado = traduccion.src  # Ej: 'en', 'fr', 'it'

                        # Mostrar traducción en caja derecha
                        self.box_destino.delete("0.0", "end")
                        self.box_destino.insert("0.0", f"({idioma_detectado}) -> {texto_espanol}")

                        # 5. Audio (en hilo separado) en español
                        threading.Thread(target=self.reproducir_audio, args=(texto_espanol, 'es')).start()
                    except Exception as e:
                        self.box_destino.delete("0.0", "end")
                        self.box_destino.insert("0.0", f"ERROR TRADUCCIÓN: {e}")

            else:
                self.box_origen.insert("0.0",
                                       "--- No pude leer el texto ---\nIntenta mejorar la luz o enderezar el papel.")
                self.box_destino.delete("0.0", "end")

        except Exception as e:
            print(f"Error: {e}")
            self.box_origen.insert("0.0",
                                   f"ERROR TÉCNICO: {e}\n\nVerifica si tienes los idiomas instalados en Tesseract.")

        # Restaurar botón
        self.btn_traducir.configure(text="📷 ESCANEAR Y TRADUCIR (Tecla 't')", state="normal")

    def reproducir_audio(self, texto, lang='es'):
        # Reproducir audio con gTTS en el idioma indicado.
        try:
            tts = gTTS(text=texto, lang=lang)
            tts.save("voz_temp.mp3")
            playsound("voz_temp.mp3")
            os.remove("voz_temp.mp3")
        except Exception as e:
            print(f"Error de audio: {e}")


    def cerrar_app(self):
        self.cap.release()
        cv2.destroyAllWindows()
        self.destroy()

    def seleccionar_idioma(self, codigo, boton):
        # Restaurar color a todos los botones
        for btn in self.lang_buttons.values():
            btn.configure(fg_color="#2f6fad")

        # Marcar botón como seleccionado
        boton.configure(fg_color="orange")

        # Guardar idioma objetivo
        self.idioma_objetivo = codigo

        # Actualizar título
        idioma_nombre = boton.cget("text")
        self.label_titulo.configure(text=f"Lector: {IDIOMAS_OCR} ➡ Traductor: {idioma_nombre}")

        # Feedback inmediato
        self.box_destino.delete("0.0", "end")
        self.box_destino.insert("0.0", f"Idioma de traducción seleccionado: {idioma_nombre}.")



if __name__ == "__main__":
    app = TraductorApp()
    app.mainloop()