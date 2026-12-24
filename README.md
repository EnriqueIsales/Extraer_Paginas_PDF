# 📄 Gestor de PDFs (GUI en Python)

Aplicación con interfaz gráfica (GUI) desarrollada en Python con **Tkinter** y **pypdf** para extraer páginas, unir múltiples PDFs, eliminar páginas sobrantes, comprimir archivos y realizar modificaciones básicas de forma sencilla.

---

## 🚀 Funcionalidades

1. **📄 Extraer Páginas**
   - Extrae páginas individuales o rangos (por ejemplo, `1,3,5-7`) en un nuevo PDF.
   - Muestra el total de páginas y el tamaño del archivo seleccionado.
2. **🔗 Unir PDFs (2 o más archivos)**
   - Permite seleccionar múltiples archivos PDF (en uno o varios pasos).
   - Permite reordenarlos (**Subir / Bajar**), quitar elementos o limpiar la lista antes de unirlos.
3. **🗑️ Eliminar Páginas**
   - Elimina páginas específicas o rangos (por ejemplo, `2,4,6-8`) y genera un nuevo PDF sin ellas.
4. **🗜️ Comprimir PDF**
   - **Básica (sin pérdida):** comprime flujos internos y elimina objetos duplicados/huérfanos.
   - **Media (recomendada):** además optimiza imágenes embebidas (calidad 70%).
   - **Alta (máxima compresión):** reduce más la calidad y resolución de imágenes grandes (calidad 40%).
   - Muestra la comparativa de tamaño antes y después de comprimir.
5. **✏️ Modificar PDF**
   - **Rotar páginas:** rota todas o páginas específicas en `90°`, `180°` o `270°`.
   - **Reordenar páginas:** reorganiza las páginas según el orden indicado (por ejemplo, `3,1,2,4-6` o `5-1`).
   - **Editar metadatos:** lee y permite modificar Título, Autor, Asunto y Palabras clave.

---

## 🛠️ Requisitos

- Python 3.8 o superior
- Paquetes necesarios:
  - `pypdf` (procesamiento de PDFs)
  - `pillow` (recomendado, para la compresión de imágenes en niveles Media y Alta)
  - `tkinter` (incluido en la biblioteca estándar de Python)

---

## ⚙️ Instalación

1. Instala las dependencias:

   ```bash
   pip install pypdf pillow
   ```

2. (Solo Linux) Verifica que Tkinter esté instalado:

   ```bash
   sudo apt-get install python3-tk
   ```

---

## 📖 Uso

Ejecuta la aplicación desde la carpeta del proyecto:

```bash
python separar.py
```

### Ejecutar como aplicación portátil (`.exe`) sin instalar Python

En la carpeta `dist/` se encuentra el ejecutable portátil **`GestorPDF.exe`** con su propio ícono:

- Puedes copiar **`dist\GestorPDF.exe`** a cualquier otra computadora con Windows (USB, correo, nube) y abrirlo con doble clic, **sin necesidad de instalar Python ni librerías**.
- Si modificas el código y quieres volver a generar el `.exe`, ejecuta `build_exe.bat` (requiere `pip install pyinstaller`).

### Estructura del proyecto

- `separar.py`: Interfaz gráfica con pestañas (`ttk.Notebook`) para todas las herramientas.
- `pdf_operations.py`: Lógica de procesamiento de PDFs (extracción, unión, eliminación, compresión y modificación).
- `icon.ico`: Ícono de la aplicación para Windows.
- `build_exe.bat`: Script para compilar el ejecutable portátil `dist\GestorPDF.exe`.
