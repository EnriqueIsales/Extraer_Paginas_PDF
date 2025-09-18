# 📄 Extractor de Páginas PDF

Una aplicación con interfaz gráfica (GUI) desarrollada en Python con **Tkinter** para extraer páginas específicas de un archivo PDF y guardarlas en un nuevo PDF de manera sencilla y eficiente.

---

## 🚀 Características

- 📂 **Selección de archivos:** Elige el PDF de entrada mediante un explorador de archivos.
- 📄 **Extracción flexible:** Especifica páginas individuales (por ejemplo, `1,3,5`) o rangos (por ejemplo, `5-7`).
- 💾 **Destino personalizado:** Define la ruta de salida para el nuevo PDF.
- 🛑 **Manejo de errores:** Mensajes claros para entradas inválidas o problemas con archivos.
- 🛠️ **Tecnologías:** Usa `pypdf` para procesar PDFs y `tkinter` para la interfaz gráfica.

---

## 📋 Tabla de Contenidos

1. [Características](#-características)  
2. [Requisitos](#-requisitos)  
3. [Instalación](#-instalación)  
4. [Uso](#-uso)  
5. [Ejemplo](#-ejemplo)  

---

## 🛠️ Requisitos

- Python 3.6 o superior
- Paquetes necesarios:
  - `pypdf` (para el procesamiento de PDFs)
  - `tkinter` (incluido con Python estándar)

---

## ⚙️ Instalación

1. Clona el repositorio:
    - git clone https://github.com/tu-usuario/pdf-extractor-gui.git
    - cd pdf-extractor-gui

2. Instala las dependencias:

    - pip install pypdf


3. Verifica Tkinter:
    - Ubuntu/Debian:
        - sudo apt-get install python3-tk


## 📖 Uso

1. Ejecuta la aplicación:
    - python pdf_extractor_gui.py


2. En la interfaz gráfica:
 - Haz clic en "Buscar" junto a "Seleccionar PDF" para elegir el archivo PDF de entrada.

 - Ingresa las páginas en el campo "Páginas a Extraer" (por ejemplo, 1,3,5-7).

 - Haz clic en "Buscar" junto a "Seleccione ruta de destino de PDF" para definir la ubicación del archivo de salida.

 - Presiona "Extraer Páginas" para generar el nuevo PDF.

 - Resultado: El PDF con las páginas seleccionadas se guardará en la ruta especificada.


## 📝 Ejemplo

- Para extraer las páginas 1, 3, 5-7 de entrada.pdf y guardarlas en salida.pdf:
- Selecciona entrada.pdf en el campo de entrada.
- Ingresa 1,3,5-7 en el campo de páginas.
- Elige salida.pdf como archivo de salida.
- Haz clic en "Extraer Páginas".
- Resultado: Se creará salida.pdf con las páginas especificadas.
