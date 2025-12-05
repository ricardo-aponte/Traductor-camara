import os

ruta = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

if os.path.exists(ruta):
    print("✅ ¡El archivo EXISTE y Python lo ve!")
else:
    print("❌ Python NO encuentra el archivo.")
    print("Verificando contenido de la carpeta...")
    folder = r'C:\Program Files\Tesseract-OCR'
    if os.path.exists(folder):
        print(f"Archivos en {folder}:")
        for archivo in os.listdir(folder):
            print(f" - {archivo}")
    else:
        print("❌ Ni siquiera existe la carpeta Tesseract-OCR.")