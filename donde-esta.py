import os

# Lista de lugares probables donde puede estar (según lo que hemos hablado)
rutas_a_probar = [
    r'C:\Tesseract-OCR\tesseract.exe',
    r'C:\Tesseract\tesseract.exe',
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Users\LENOVO\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'
]

print("--- BUSCANDO TESSERACT ---")
encontrado = False

for ruta in rutas_a_probar:
    if os.path.exists(ruta):
        print(f"✅ ¡LO ENCONTRÉ AQUÍ!: {ruta}")
        print("copia esa linea exacta y ponla en tu codigo.")
        encontrado = True
        break  # Dejamos de buscar si ya lo encontramos
    else:
        print(f"❌ No está en: {ruta}")

if not encontrado:
    print("\n--- RESULTADO: NO LO ENCUENTRO ---")
    print("Por favor, ve a la carpeta C: donde lo pegaste, entra, copia la ruta de arriba")
    print("y pégala aquí en el chat para que yo te de la línea de código.")