import tkinter as tk
from tkinter import filedialog, messagebox
from pypdf import PdfReader, PdfWriter
import os

class PDFExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Extraer Paginas PDF ")
        self.root.geometry("600x400")

        # Variables
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.pages_input = tk.StringVar()

        # GUI Elements
        # PDF de entrada
        tk.Label(root, text="Seleccionar PDF:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(root, textvariable=self.input_path, width=50).grid(row=0, column=1, padx=10, pady=10)
        tk.Button(root, text="Buscar", command=self.buscar_entrada).grid(row=0, column=2, padx=10, pady=10)

        # Pagina a extraer
        tk.Label(root, text="Paginas a Extraer (1,3,5-7):").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(root, textvariable=self.pages_input, width=50).grid(row=1, column=1, padx=10, pady=10)

        # Salida de PDF Destino
        tk.Label(root, text="Seleccione ruta de destino de PDF:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        tk.Entry(root, textvariable=self.output_path, width=50).grid(row=2, column=1, padx=10, pady=10)
        tk.Button(root, text="Buscar", command=self.buscar_salida).grid(row=2, column=2, padx=10, pady=10)

        # Extraer boton
        tk.Button(root, text="Extraer Paginas", command=self.extraer_paginas).grid(row=3, column=0, columnspan=3, pady=20)

    def buscar_entrada(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF archivo", "*.pdf")])
        if file_path:
            self.input_path.set(file_path)

    def buscar_salida(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF archivo", "*.pdf")])
        if file_path:
            self.output_path.set(file_path)

    def parse_pages(self, pages_str):
        """Ingrese la entrada de la página (por ejemplo, '1,3,5-7') en una lista de números de página."""
        pages = []
        try:
            for part in pages_str.replace(" ", "").split(","):
                if "-" in part:
                    start, end = map(int, part.split("-"))
                    pages.extend(range(start, end + 1))
                else:
                    pages.append(int(part))
            return sorted(list(set(pages)))  # Remove duplicates and sort
        except ValueError:
            messagebox.showerror("Error", "Formato de página no válido. Use números, comas y rangos (p. ej., 1,3,5-7).")
            return []

    def extraer_pdf_paginas(self, input_pdf, output_pdf, pages):
        try:
            # Leer el PDF de entrada
            reader = PdfReader(input_pdf)
            writer = PdfWriter()
            
            # Extraer las páginas específicas
            for page_num in pages:
                if page_num < 1 or page_num > len(reader.pages):
                    messagebox.showwarning("Warning", f"Página {page_num} no válida, se omite.")
                    continue
                writer.add_page(reader.pages[page_num - 1])
            
            # Guardar el nuevo PDF
            with open(output_pdf, 'wb') as output_file:
                writer.write(output_file)
            messagebox.showinfo("Success", f"Resultado creado: {output_pdf}")
        except Exception as e:
            messagebox.showerror("Error", f"Fallo en proceso PDF: {str(e)}")

    def extraer_paginas(self):
        input_pdf = self.input_path.get()
        output_pdf = self.output_path.get()
        pages_str = self.pages_input.get()

        # Validate inputs
        if not input_pdf or not os.path.exists(input_pdf):
            messagebox.showerror("Error", "Seleccione un archivo PDF de entrada válido.")
            return
        if not output_pdf:
            messagebox.showerror("Error", "Especifique un archivo PDF de salida.")
            return
        if not pages_str:
            messagebox.showerror("Error", "Por favor, especifique las páginas a extraer.")
            return

        # Separar paginas
        pages = self.parse_pages(pages_str)
        if not pages:
            return

        # Extraer paginas
        self.extraer_pdf_paginas(input_pdf, output_pdf, pages)

def main():
    root = tk.Tk()
    app = PDFExtractorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()