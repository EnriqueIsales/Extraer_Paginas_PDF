import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import List, Tuple

from pdf_operations import (
    HAS_PIL,
    compress_pdf,
    delete_pages,
    extract_pages,
    format_size,
    get_pdf_info,
    merge_pdfs,
    reorder_pages,
    rotate_pages,
    update_metadata,
)


def _resource_path(relative_path: str) -> str:
    """Devuelve la ruta absoluta de un recurso, compatible con PyInstaller."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


def _suggest_output(input_path: str, suffix: str) -> str:
    """Genera una ruta de salida sugerida basada en el archivo de entrada."""
    base, ext = os.path.splitext(input_path)
    return f"{base}_{suffix}{ext or '.pdf'}"


class PDFToolsApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Gestor de PDFs")
        self.root.geometry("760x560")
        self.root.minsize(700, 500)

        icon_path = _resource_path("icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except Exception:
                pass

        self._configure_style()

        # Contenedor principal
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Pestañas
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self._build_extract_tab()
        self._build_merge_tab()
        self._build_delete_tab()
        self._build_compress_tab()
        self._build_modify_tab()

        # Barra de estado
        self.status_var = tk.StringVar(value="Listo.")
        status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor="w",
            padding=(8, 4),
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def _configure_style(self):
        style = ttk.Style()
        available = style.theme_names()
        for preferred in ("vista", "xpnative", "clam"):
            if preferred in available:
                style.theme_use(preferred)
                break
        style.configure("Action.TButton", padding=(14, 6), font=("Segoe UI", 10, "bold"))
        style.configure("Info.TLabel", foreground="#444444")

    def _set_status(self, message: str):
        self.status_var.set(message)
        self.root.update_idletasks()

    def _ask_open_pdf(self) -> str:
        return filedialog.askopenfilename(
            title="Seleccionar archivo PDF",
            filetypes=[("Archivos PDF", "*.pdf"), ("Todos los archivos", "*.*")],
        )

    def _ask_save_pdf(self, initial_path: str = "") -> str:
        initialdir = os.path.dirname(initial_path) if initial_path else ""
        initialfile = os.path.basename(initial_path) if initial_path else ""
        return filedialog.asksaveasfilename(
            title="Guardar PDF como",
            defaultextension=".pdf",
            initialdir=initialdir or None,
            initialfile=initialfile or None,
            filetypes=[("Archivos PDF", "*.pdf")],
        )

    # =========================================================================
    # Pestaña 1: Extraer Páginas
    # =========================================================================
    def _build_extract_tab(self):
        tab = ttk.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text=" Extraer Páginas ")
        tab.columnconfigure(1, weight=1)

        self.ext_input = tk.StringVar()
        self.ext_pages = tk.StringVar()
        self.ext_output = tk.StringVar()
        self.ext_info = tk.StringVar(value="Ningún archivo seleccionado.")

        ttk.Label(tab, text="PDF de entrada:").grid(row=0, column=0, sticky="w", pady=6)
        ttk.Entry(tab, textvariable=self.ext_input).grid(row=0, column=1, sticky="ew", padx=8, pady=6)
        ttk.Button(tab, text="Buscar...", command=self._ext_browse_input).grid(row=0, column=2, pady=6)

        ttk.Label(tab, textvariable=self.ext_info, style="Info.TLabel").grid(
            row=1, column=1, sticky="w", padx=8, pady=(0, 8)
        )

        ttk.Label(tab, text="Páginas a extraer (ej. 1,3,5-7):").grid(row=2, column=0, sticky="w", pady=6)
        ttk.Entry(tab, textvariable=self.ext_pages).grid(row=2, column=1, sticky="ew", padx=8, pady=6)

        ttk.Label(tab, text="PDF de salida:").grid(row=3, column=0, sticky="w", pady=6)
        ttk.Entry(tab, textvariable=self.ext_output).grid(row=3, column=1, sticky="ew", padx=8, pady=6)
        ttk.Button(tab, text="Guardar como...", command=self._ext_browse_output).grid(row=3, column=2, pady=6)

        ttk.Button(
            tab, text="Extraer Páginas", style="Action.TButton", command=self._run_extract
        ).grid(row=4, column=0, columnspan=3, pady=20)

    def _ext_browse_input(self):
        path = self._ask_open_pdf()
        if not path:
            return
        try:
            info = get_pdf_info(path)
            self.ext_input.set(path)
            self.ext_info.set(
                f"Total: {info['num_pages']} página(s)  |  Tamaño: {format_size(info['size_bytes'])}"
            )
            if not self.ext_output.get():
                self.ext_output.set(_suggest_output(path, "extraido"))
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo leer el PDF:\n{exc}")

    def _ext_browse_output(self):
        path = self._ask_save_pdf(self.ext_output.get())
        if path:
            self.ext_output.set(path)

    def _run_extract(self):
        inp = self.ext_input.get().strip()
        out = self.ext_output.get().strip()
        pages_str = self.ext_pages.get().strip()

        if not inp or not os.path.exists(inp):
            messagebox.showerror("Error", "Seleccione un archivo PDF de entrada válido.")
            return
        if not out:
            messagebox.showerror("Error", "Especifique un archivo PDF de salida.")
            return

        try:
            self._set_status("Extrayendo páginas...")
            extracted, skipped = extract_pages(inp, out, pages_str)
            msg = f"Se extrajeron {extracted} página(s) en:\n{out}"
            if skipped:
                msg += f"\n\nPáginas omitidas (fuera de rango): {', '.join(map(str, skipped))}"
            self._set_status(f"Extracción completada ({extracted} páginas).")
            messagebox.showinfo("Éxito", msg)
        except Exception as exc:
            self._set_status("Error al extraer páginas.")
            messagebox.showerror("Error", str(exc))

    # =========================================================================
    # Pestaña 2: Unir PDFs
    # =========================================================================
    def _build_merge_tab(self):
        tab = ttk.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text=" Unir PDFs ")
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

        # Lista de tuplas: (ruta_archivo, num_paginas)
        self.merge_files: List[Tuple[str, int]] = []
        self.merge_output = tk.StringVar()
        self.merge_summary = tk.StringVar(value="0 archivos seleccionados (0 páginas en total)")

        ttk.Label(
            tab, text="Agregue 2 o más archivos PDF y ordénelos en la secuencia deseada:"
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        # Frame de lista + scrollbar
        list_frame = ttk.Frame(tab)
        list_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        self.merge_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED, activestyle="none")
        self.merge_listbox.grid(row=0, column=0, sticky="nsew")

        yscroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.merge_listbox.yview)
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.merge_listbox.xview)
        xscroll.grid(row=1, column=0, sticky="ew")
        self.merge_listbox.config(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

        # Botones laterales
        btn_frame = ttk.Frame(tab)
        btn_frame.grid(row=1, column=1, sticky="ns")
        ttk.Button(btn_frame, text="Agregar PDF(s)...", width=16, command=self._merge_add_files).pack(pady=3)
        ttk.Button(btn_frame, text="Subir ↑", width=16, command=self._merge_move_up).pack(pady=3)
        ttk.Button(btn_frame, text="Bajar ↓", width=16, command=self._merge_move_down).pack(pady=3)
        ttk.Separator(btn_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)
        ttk.Button(btn_frame, text="Quitar seleccionado", width=16, command=self._merge_remove).pack(pady=3)
        ttk.Button(btn_frame, text="Limpiar lista", width=16, command=self._merge_clear).pack(pady=3)

        ttk.Label(tab, textvariable=self.merge_summary, style="Info.TLabel").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(6, 10)
        )

        # Destino
        out_frame = ttk.Frame(tab)
        out_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=4)
        out_frame.columnconfigure(1, weight=1)
        ttk.Label(out_frame, text="PDF unido de salida:").grid(row=0, column=0, sticky="w")
        ttk.Entry(out_frame, textvariable=self.merge_output).grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Button(out_frame, text="Guardar como...", command=self._merge_browse_output).grid(row=0, column=2)

        ttk.Button(
            tab, text="Unir PDFs", style="Action.TButton", command=self._run_merge
        ).grid(row=4, column=0, columnspan=2, pady=14)

    def _refresh_merge_listbox(self, select_indices: List[int] = None):
        self.merge_listbox.delete(0, tk.END)
        total_pages = 0
        for idx, (path, pages) in enumerate(self.merge_files, start=1):
            total_pages += pages
            name = os.path.basename(path)
            self.merge_listbox.insert(tk.END, f"{idx}. {name}  ({pages} pág.)  —  {path}")
        self.merge_summary.set(
            f"{len(self.merge_files)} archivo(s) seleccionado(s) ({total_pages} páginas en total)"
        )
        if select_indices:
            for i in select_indices:
                if 0 <= i < len(self.merge_files):
                    self.merge_listbox.selection_set(i)

    def _merge_add_files(self):
        paths = filedialog.askopenfilenames(
            title="Seleccionar archivos PDF para unir",
            filetypes=[("Archivos PDF", "*.pdf"), ("Todos los archivos", "*.*")],
        )
        if not paths:
            return

        errors = []
        for path in paths:
            try:
                info = get_pdf_info(path)
                self.merge_files.append((path, int(info["num_pages"])))
            except Exception as exc:
                errors.append(f"{os.path.basename(path)}: {exc}")

        if self.merge_files and not self.merge_output.get():
            first_dir = os.path.dirname(self.merge_files[0][0])
            self.merge_output.set(os.path.join(first_dir, "pdfs_unidos.pdf"))

        self._refresh_merge_listbox()
        if errors:
            messagebox.showwarning(
                "Advertencia", "Algunos archivos no se pudieron agregar:\n" + "\n".join(errors)
            )

    def _merge_move_up(self):
        sel = list(self.merge_listbox.curselection())
        if not sel or sel[0] == 0:
            return
        new_sel = []
        for idx in sel:
            self.merge_files[idx - 1], self.merge_files[idx] = (
                self.merge_files[idx],
                self.merge_files[idx - 1],
            )
            new_sel.append(idx - 1)
        self._refresh_merge_listbox(new_sel)

    def _merge_move_down(self):
        sel = list(self.merge_listbox.curselection())
        if not sel or sel[-1] == len(self.merge_files) - 1:
            return
        new_sel = []
        for idx in reversed(sel):
            self.merge_files[idx + 1], self.merge_files[idx] = (
                self.merge_files[idx],
                self.merge_files[idx + 1],
            )
            new_sel.append(idx + 1)
        self._refresh_merge_listbox(new_sel)

    def _merge_remove(self):
        sel = list(self.merge_listbox.curselection())
        if not sel:
            return
        for idx in reversed(sel):
            del self.merge_files[idx]
        self._refresh_merge_listbox()

    def _merge_clear(self):
        self.merge_files.clear()
        self._refresh_merge_listbox()

    def _merge_browse_output(self):
        path = self._ask_save_pdf(self.merge_output.get())
        if path:
            self.merge_output.set(path)

    def _run_merge(self):
        if len(self.merge_files) < 2:
            messagebox.showerror("Error", "Agregue al menos 2 archivos PDF para unir.")
            return
        out = self.merge_output.get().strip()
        if not out:
            messagebox.showerror("Error", "Especifique un archivo PDF de salida.")
            return

        try:
            self._set_status("Uniendo archivos PDF...")
            paths = [p for p, _ in self.merge_files]
            total_pages = merge_pdfs(paths, out)
            self._set_status(f"Unión completada ({len(paths)} archivos, {total_pages} páginas).")
            messagebox.showinfo(
                "Éxito",
                f"Se unieron {len(paths)} archivos PDF ({total_pages} páginas en total).\n\nGuardado en:\n{out}",
            )
        except Exception as exc:
            self._set_status("Error al unir PDFs.")
            messagebox.showerror("Error", str(exc))

    # =========================================================================
    # Pestaña 3: Eliminar Páginas
    # =========================================================================
    def _build_delete_tab(self):
        tab = ttk.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text=" Eliminar Páginas ")
        tab.columnconfigure(1, weight=1)

        self.del_input = tk.StringVar()
        self.del_pages = tk.StringVar()
        self.del_output = tk.StringVar()
        self.del_info = tk.StringVar(value="Ningún archivo seleccionado.")

        ttk.Label(tab, text="PDF de entrada:").grid(row=0, column=0, sticky="w", pady=6)
        ttk.Entry(tab, textvariable=self.del_input).grid(row=0, column=1, sticky="ew", padx=8, pady=6)
        ttk.Button(tab, text="Buscar...", command=self._del_browse_input).grid(row=0, column=2, pady=6)

        ttk.Label(tab, textvariable=self.del_info, style="Info.TLabel").grid(
            row=1, column=1, sticky="w", padx=8, pady=(0, 8)
        )

        ttk.Label(tab, text="Páginas a eliminar (ej. 2,4,6-8):").grid(row=2, column=0, sticky="w", pady=6)
        ttk.Entry(tab, textvariable=self.del_pages).grid(row=2, column=1, sticky="ew", padx=8, pady=6)

        ttk.Label(tab, text="PDF de salida:").grid(row=3, column=0, sticky="w", pady=6)
        ttk.Entry(tab, textvariable=self.del_output).grid(row=3, column=1, sticky="ew", padx=8, pady=6)
        ttk.Button(tab, text="Guardar como...", command=self._del_browse_output).grid(row=3, column=2, pady=6)

        ttk.Button(
            tab, text="Eliminar Páginas", style="Action.TButton", command=self._run_delete
        ).grid(row=4, column=0, columnspan=3, pady=20)

    def _del_browse_input(self):
        path = self._ask_open_pdf()
        if not path:
            return
        try:
            info = get_pdf_info(path)
            self.del_input.set(path)
            self.del_info.set(
                f"Total: {info['num_pages']} página(s)  |  Tamaño: {format_size(info['size_bytes'])}"
            )
            if not self.del_output.get():
                self.del_output.set(_suggest_output(path, "sin_paginas"))
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo leer el PDF:\n{exc}")

    def _del_browse_output(self):
        path = self._ask_save_pdf(self.del_output.get())
        if path:
            self.del_output.set(path)

    def _run_delete(self):
        inp = self.del_input.get().strip()
        out = self.del_output.get().strip()
        pages_str = self.del_pages.get().strip()

        if not inp or not os.path.exists(inp):
            messagebox.showerror("Error", "Seleccione un archivo PDF de entrada válido.")
            return
        if not out:
            messagebox.showerror("Error", "Especifique un archivo PDF de salida.")
            return

        try:
            self._set_status("Eliminando páginas...")
            removed, remaining, invalid = delete_pages(inp, out, pages_str)
            msg = (
                f"Se eliminaron {removed} página(s). El nuevo PDF tiene {remaining} página(s).\n\n"
                f"Guardado en:\n{out}"
            )
            if invalid:
                msg += f"\n\nPáginas omitidas (fuera de rango): {', '.join(map(str, invalid))}"
            self._set_status(f"Eliminación completada ({removed} eliminadas, {remaining} restantes).")
            messagebox.showinfo("Éxito", msg)
        except Exception as exc:
            self._set_status("Error al eliminar páginas.")
            messagebox.showerror("Error", str(exc))

    # =========================================================================
    # Pestaña 4: Comprimir PDF
    # =========================================================================
    def _build_compress_tab(self):
        tab = ttk.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text=" Comprimir PDF ")
        tab.columnconfigure(1, weight=1)

        self.cmp_input = tk.StringVar()
        self.cmp_output = tk.StringVar()
        self.cmp_level = tk.StringVar(value="media")
        self.cmp_info = tk.StringVar(value="Ningún archivo seleccionado.")
        self.cmp_result = tk.StringVar(value="")

        ttk.Label(tab, text="PDF a comprimir:").grid(row=0, column=0, sticky="w", pady=6)
        ttk.Entry(tab, textvariable=self.cmp_input).grid(row=0, column=1, sticky="ew", padx=8, pady=6)
        ttk.Button(tab, text="Buscar...", command=self._cmp_browse_input).grid(row=0, column=2, pady=6)

        ttk.Label(tab, textvariable=self.cmp_info, style="Info.TLabel").grid(
            row=1, column=1, sticky="w", padx=8, pady=(0, 10)
        )

        # Niveles de compresión
        level_frame = ttk.LabelFrame(tab, text="Nivel de compresión", padding=10)
        level_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=6)

        ttk.Radiobutton(
            level_frame,
            text="Básica (sin pérdida) — Comprime estructura interna y elimina objetos duplicados.",
            variable=self.cmp_level,
            value="basica",
        ).pack(anchor="w", pady=2)
        ttk.Radiobutton(
            level_frame,
            text="Media (recomendada) — Optimiza imágenes embebidas (calidad 70%) y flujos internos.",
            variable=self.cmp_level,
            value="media",
        ).pack(anchor="w", pady=2)
        ttk.Radiobutton(
            level_frame,
            text="Alta (máxima compresión) — Reduce más la calidad/resolución de imágenes (calidad 40%).",
            variable=self.cmp_level,
            value="alta",
        ).pack(anchor="w", pady=2)

        if not HAS_PIL:
            ttk.Label(
                level_frame,
                text="Nota: Pillow no está instalado; solo se aplicará compresión estructural.",
                foreground="#a94442",
            ).pack(anchor="w", pady=(6, 0))

        ttk.Label(tab, text="PDF comprimido de salida:").grid(row=3, column=0, sticky="w", pady=10)
        ttk.Entry(tab, textvariable=self.cmp_output).grid(row=3, column=1, sticky="ew", padx=8, pady=10)
        ttk.Button(tab, text="Guardar como...", command=self._cmp_browse_output).grid(row=3, column=2, pady=10)

        ttk.Button(
            tab, text="Comprimir PDF", style="Action.TButton", command=self._run_compress
        ).grid(row=4, column=0, columnspan=3, pady=12)

        ttk.Label(tab, textvariable=self.cmp_result, font=("Segoe UI", 9, "bold"), foreground="#1b5e20").grid(
            row=5, column=0, columnspan=3, pady=(4, 0)
        )

    def _cmp_browse_input(self):
        path = self._ask_open_pdf()
        if not path:
            return
        try:
            info = get_pdf_info(path)
            self.cmp_input.set(path)
            self.cmp_info.set(
                f"Total: {info['num_pages']} página(s)  |  Tamaño actual: {format_size(info['size_bytes'])}"
            )
            self.cmp_result.set("")
            if not self.cmp_output.get():
                self.cmp_output.set(_suggest_output(path, "comprimido"))
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo leer el PDF:\n{exc}")

    def _cmp_browse_output(self):
        path = self._ask_save_pdf(self.cmp_output.get())
        if path:
            self.cmp_output.set(path)

    def _run_compress(self):
        inp = self.cmp_input.get().strip()
        out = self.cmp_output.get().strip()
        level = self.cmp_level.get()

        if not inp or not os.path.exists(inp):
            messagebox.showerror("Error", "Seleccione un archivo PDF de entrada válido.")
            return
        if not out:
            messagebox.showerror("Error", "Especifique un archivo PDF de salida.")
            return

        try:
            self._set_status("Comprimiendo PDF (esto puede tardar unos segundos)...")
            orig_size, final_size = compress_pdf(inp, out, level=level)
            diff = orig_size - final_size
            pct = (diff / orig_size * 100) if orig_size > 0 else 0.0

            summary = (
                f"Original: {format_size(orig_size)}  →  Comprimido: {format_size(final_size)}  "
                f"({pct:+.1f}% reducción)" if diff >= 0 else
                f"Original: {format_size(orig_size)}  →  Final: {format_size(final_size)} "
                "(el archivo ya estaba altamente comprimido)"
            )
            self.cmp_result.set(summary)
            self._set_status("Compresión finalizada.")
            messagebox.showinfo("Éxito", f"{summary}\n\nGuardado en:\n{out}")
        except Exception as exc:
            self._set_status("Error al comprimir PDF.")
            messagebox.showerror("Error", str(exc))

    # =========================================================================
    # Pestaña 5: Modificar PDF (Rotar, Reordenar, Metadatos)
    # =========================================================================
    def _build_modify_tab(self):
        tab = ttk.Frame(self.notebook, padding=14)
        self.notebook.add(tab, text=" Modificar PDF ")
        tab.columnconfigure(1, weight=1)

        self.mod_input = tk.StringVar()
        self.mod_output = tk.StringVar()
        self.mod_info = tk.StringVar(value="Ningún archivo seleccionado.")

        # Selección de archivo común para las modificaciones
        ttk.Label(tab, text="PDF a modificar:").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(tab, textvariable=self.mod_input).grid(row=0, column=1, sticky="ew", padx=8, pady=4)
        ttk.Button(tab, text="Buscar...", command=self._mod_browse_input).grid(row=0, column=2, pady=4)

        ttk.Label(tab, textvariable=self.mod_info, style="Info.TLabel").grid(
            row=1, column=1, sticky="w", padx=8, pady=(0, 6)
        )

        ttk.Label(tab, text="PDF de salida:").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(tab, textvariable=self.mod_output).grid(row=2, column=1, sticky="ew", padx=8, pady=4)
        ttk.Button(tab, text="Guardar como...", command=self._mod_browse_output).grid(row=2, column=2, pady=4)

        # Sub-pestañas para cada tipo de modificación
        sub_nb = ttk.Notebook(tab)
        sub_nb.grid(row=3, column=0, columnspan=3, sticky="nsew", pady=(10, 0))
        tab.rowconfigure(3, weight=1)

        # --- Sub-pestaña: Rotar ---
        rot_tab = ttk.Frame(sub_nb, padding=12)
        sub_nb.add(rot_tab, text=" Rotar Páginas ")
        rot_tab.columnconfigure(1, weight=1)

        self.rot_angle = tk.IntVar(value=90)
        self.rot_pages = tk.StringVar()

        ttk.Label(rot_tab, text="Ángulo (sentido horario):").grid(row=0, column=0, sticky="w", pady=6)
        angle_frame = ttk.Frame(rot_tab)
        angle_frame.grid(row=0, column=1, sticky="w", padx=8)
        for deg in (90, 180, 270):
            ttk.Radiobutton(angle_frame, text=f"{deg}°", variable=self.rot_angle, value=deg).pack(
                side=tk.LEFT, padx=(0, 14)
            )

        ttk.Label(rot_tab, text="Páginas (vacío = todas):").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Entry(rot_tab, textvariable=self.rot_pages).grid(row=1, column=1, sticky="ew", padx=8, pady=6)
        ttk.Label(rot_tab, text="Ejemplo: 1,3,5-7", style="Info.TLabel").grid(
            row=2, column=1, sticky="w", padx=8
        )

        ttk.Button(
            rot_tab, text="Rotar y Guardar", style="Action.TButton", command=self._run_rotate
        ).grid(row=3, column=0, columnspan=2, pady=16)

        # --- Sub-pestaña: Reordenar ---
        ord_tab = ttk.Frame(sub_nb, padding=12)
        sub_nb.add(ord_tab, text=" Reordenar Páginas ")
        ord_tab.columnconfigure(1, weight=1)

        self.ord_pages = tk.StringVar()

        ttk.Label(ord_tab, text="Nuevo orden de páginas:").grid(row=0, column=0, sticky="w", pady=6)
        ttk.Entry(ord_tab, textvariable=self.ord_pages).grid(row=0, column=1, sticky="ew", padx=8, pady=6)
        ttk.Label(
            ord_tab,
            text="Ejemplo: 3,1,2,4-6 (también admite rangos inversos como 5-1).",
            style="Info.TLabel",
        ).grid(row=1, column=1, sticky="w", padx=8)

        ttk.Button(
            ord_tab, text="Reordenar y Guardar", style="Action.TButton", command=self._run_reorder
        ).grid(row=2, column=0, columnspan=2, pady=16)

        # --- Sub-pestaña: Metadatos ---
        meta_tab = ttk.Frame(sub_nb, padding=12)
        sub_nb.add(meta_tab, text=" Editar Metadatos ")
        meta_tab.columnconfigure(1, weight=1)

        self.meta_title = tk.StringVar()
        self.meta_author = tk.StringVar()
        self.meta_subject = tk.StringVar()
        self.meta_keywords = tk.StringVar()

        fields = [
            ("Título:", self.meta_title),
            ("Autor:", self.meta_author),
            ("Asunto:", self.meta_subject),
            ("Palabras clave:", self.meta_keywords),
        ]
        for row_idx, (label, var) in enumerate(fields):
            ttk.Label(meta_tab, text=label).grid(row=row_idx, column=0, sticky="w", pady=4)
            ttk.Entry(meta_tab, textvariable=var).grid(row=row_idx, column=1, sticky="ew", padx=8, pady=4)

        ttk.Button(
            meta_tab, text="Guardar Metadatos", style="Action.TButton", command=self._run_metadata
        ).grid(row=len(fields), column=0, columnspan=2, pady=12)

    def _mod_browse_input(self):
        path = self._ask_open_pdf()
        if not path:
            return
        try:
            info = get_pdf_info(path)
            self.mod_input.set(path)
            self.mod_info.set(
                f"Total: {info['num_pages']} página(s)  |  Tamaño: {format_size(info['size_bytes'])}"
            )
            meta = info["metadata"]
            self.meta_title.set(meta["title"])
            self.meta_author.set(meta["author"])
            self.meta_subject.set(meta["subject"])
            self.meta_keywords.set(meta["keywords"])
            if not self.mod_output.get():
                self.mod_output.set(_suggest_output(path, "modificado"))
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo leer el PDF:\n{exc}")

    def _mod_browse_output(self):
        path = self._ask_save_pdf(self.mod_output.get())
        if path:
            self.mod_output.set(path)

    def _validate_mod_paths(self) -> Tuple[str, str]:
        inp = self.mod_input.get().strip()
        out = self.mod_output.get().strip()
        if not inp or not os.path.exists(inp):
            raise ValueError("Seleccione un archivo PDF de entrada válido.")
        if not out:
            raise ValueError("Especifique un archivo PDF de salida.")
        return inp, out

    def _run_rotate(self):
        try:
            inp, out = self._validate_mod_paths()
            angle = self.rot_angle.get()
            pages_str = self.rot_pages.get().strip() or None
            self._set_status("Rotando páginas...")
            rotated, skipped = rotate_pages(inp, out, angle=angle, pages_str=pages_str)
            msg = f"Se rotaron {rotated} página(s) ({angle}°).\n\nGuardado en:\n{out}"
            if skipped:
                msg += f"\n\nPáginas omitidas (fuera de rango): {', '.join(map(str, skipped))}"
            self._set_status(f"Rotación completada ({rotated} páginas).")
            messagebox.showinfo("Éxito", msg)
        except Exception as exc:
            self._set_status("Error al rotar páginas.")
            messagebox.showerror("Error", str(exc))

    def _run_reorder(self):
        try:
            inp, out = self._validate_mod_paths()
            order_str = self.ord_pages.get().strip()
            self._set_status("Reordenando páginas...")
            count = reorder_pages(inp, out, order_str=order_str)
            self._set_status(f"Reordenamiento completado ({count} páginas).")
            messagebox.showinfo(
                "Éxito", f"PDF reordenado con {count} página(s).\n\nGuardado en:\n{out}"
            )
        except Exception as exc:
            self._set_status("Error al reordenar páginas.")
            messagebox.showerror("Error", str(exc))

    def _run_metadata(self):
        try:
            inp, out = self._validate_mod_paths()
            self._set_status("Actualizando metadatos...")
            update_metadata(
                inp,
                out,
                title=self.meta_title.get(),
                author=self.meta_author.get(),
                subject=self.meta_subject.get(),
                keywords=self.meta_keywords.get(),
            )
            self._set_status("Metadatos actualizados.")
            messagebox.showinfo("Éxito", f"Metadatos actualizados correctamente.\n\nGuardado en:\n{out}")
        except Exception as exc:
            self._set_status("Error al actualizar metadatos.")
            messagebox.showerror("Error", str(exc))


def main():
    root = tk.Tk()
    PDFToolsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
