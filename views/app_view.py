# views/app_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import Callable, Optional


class AppView:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Lista de Deberes - Estructura de Datos")
        self.root.geometry("880x620")
        self.root.minsize(850, 550)

        # Componentes UI
        self.entry_titulo: Optional[tk.Entry] = None
        self.entry_desc: Optional[tk.Entry] = None
        self.entry_fecha: Optional[tk.Entry] = None
        self.tree: Optional[ttk.Treeview] = None

        self._crear_widgets()

    def _crear_widgets(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), 
                        background="#1976D2", foreground="white")

        # === Frame: Nueva Tarea ===
        frame_input = tk.LabelFrame(self.root, text="Nueva Tarea", 
                                   padx=10, pady=10, font=("Segoe UI", 10, "bold"))
        frame_input.pack(fill="x", padx=15, pady=(10, 5))

        tk.Label(frame_input, text="Titulo:", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.entry_titulo = tk.Entry(frame_input, width=30, font=("Segoe UI", 10))
        self.entry_titulo.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_input, text="Descripcion:", font=("Segoe UI", 9)).grid(row=0, column=2, sticky="e", padx=5, pady=5)
        self.entry_desc = tk.Entry(frame_input, width=35, font=("Segoe UI", 10))
        self.entry_desc.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(frame_input, text="Fecha (AAAA-MM-DD):", font=("Segoe UI", 9)).grid(row=0, column=4, sticky="e", padx=5, pady=5)
        self.entry_fecha = tk.Entry(frame_input, width=12, font=("Segoe UI", 10))
        self.entry_fecha.grid(row=0, column=5, padx=5, pady=5)
        self.entry_fecha.insert(0, datetime.now().strftime("%Y-%m-%d"))

        btn_agregar = tk.Button(frame_input, text="Agregar", command=self._on_agregar,
                                bg="#2196F3", fg="white", font=("Segoe UI", 9))
        btn_agregar.grid(row=0, column=6, padx=10)

        # === Frame: Botones superiores ===
        frame_botones = tk.Frame(self.root, padx=15, pady=5)
        frame_botones.pack(fill="x")

        tk.Button(frame_botones, text="Ordenar (proximas)", command=self._on_ordenar_asc,
                  bg="#FF9800", fg="white", font=("Segoe UI", 9)).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Ordenar (lejanas)", command=self._on_ordenar_desc,
                  bg="#FF9800", fg="white", font=("Segoe UI", 9)).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Exportar a PDF", command=self._on_exportar_pdf,
                  bg="#9C27B0", fg="white", font=("Segoe UI", 9)).pack(side="right", padx=5)

        # === Tabla de tareas ===
        frame_tree = tk.Frame(self.root, padx=15, pady=5)
        frame_tree.pack(fill="both", expand=True)

        # Columnas: incluimos "idx" (oculta) para indices reales
        columns = ("idx", "Estado", "Titulo", "Descripcion", "Fecha")
        self.tree = ttk.Treeview(frame_tree, columns=columns, show="headings", height=15)
        self.tree.pack(side="left", fill="both", expand=True)

        # Ocultar columna de indice
        self.tree.column("idx", width=0, stretch=False, minwidth=0)
        self.tree.heading("idx", text="")

        # Configurar columnas visibles
        config_columnas = {
            "Estado": 70,
            "Titulo": 180,
            "Descripcion": 350,
            "Fecha": 100
        }
        for col, width in config_columnas.items():
            self.tree.column(col, width=width, anchor="center")
            self.tree.heading(col, text=col)

        scrollbar = ttk.Scrollbar(frame_tree, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # === Botones inferiores ===
        frame_acciones = tk.Frame(self.root, padx=15, pady=5)
        frame_acciones.pack(fill="x")

        tk.Button(frame_acciones, text="Marcar/Desmarcar", command=self._on_marcar,
                  font=("Segoe UI", 9)).pack(side="left", padx=5)
                  
        tk.Button(frame_acciones, text="Eliminar", command=self._on_eliminar,
                  bg="#f44336", fg="white", font=("Segoe UI", 9)).pack(side="left", padx=5)

        # Botones para eliminacion masiva
        tk.Button(frame_acciones, text="Pendientes", 
                  command=self._on_eliminar_pendientes,
                  bg="#FF9800", fg="white", font=("Segoe UI", 9)).pack(side="right", padx=3)
                  
        tk.Button(frame_acciones, text="Completadas", 
                  command=self._on_eliminar_completadas,
                  bg="#4CAF50", fg="white", font=("Segoe UI", 9)).pack(side="right", padx=3)
                  
        tk.Button(frame_acciones, text="Todas", 
                  command=self._on_eliminar_todas,
                  bg="#607D8B", fg="white", font=("Segoe UI", 9)).pack(side="right", padx=3)

    # --- Metodos de eventos ---
    def set_on_agregar(self, callback: Callable[[str, str, str], None]):
        self._on_agregar_cb = callback

    def set_on_ordenar(self, callback: Callable[[bool], None]):
        self._on_ordenar_cb = callback

    def set_on_exportar_pdf(self, callback: Callable[[], None]):
        self._on_exportar_pdf_cb = callback

    def set_on_marcar(self, callback: Callable[[int], None]):
        self._on_marcar_cb = callback

    def set_on_eliminar(self, callback: Callable[[int], None]):
        self._on_eliminar_cb = callback

    def set_on_eliminar_pendientes(self, callback: Callable[[], None]):
        self._on_eliminar_pendientes_cb = callback

    def set_on_eliminar_completadas(self, callback: Callable[[], None]):
        self._on_eliminar_completadas_cb = callback

    def set_on_eliminar_todas(self, callback: Callable[[], None]):
        self._on_eliminar_todas_cb = callback

    def _on_agregar(self):
        if hasattr(self, '_on_agregar_cb'):
            titulo = self.entry_titulo.get().strip()
            desc = self.entry_desc.get().strip()
            fecha = self.entry_fecha.get().strip()
            self._on_agregar_cb(titulo, desc, fecha)

    def _on_ordenar_asc(self):
        if hasattr(self, '_on_ordenar_cb'):
            self._on_ordenar_cb(True)

    def _on_ordenar_desc(self):
        if hasattr(self, '_on_ordenar_cb'):
            self._on_ordenar_cb(False)

    def _on_exportar_pdf(self):
        if hasattr(self, '_on_exportar_pdf_cb'):
            self._on_exportar_pdf_cb()

    def _on_marcar(self):
        if hasattr(self, '_on_marcar_cb'):
            sel = self.tree.selection()
            if sel:
                try:
                    item = sel[0]
                    idx = int(self.tree.set(item, "idx"))
                    self._on_marcar_cb(idx)
                except (ValueError, IndexError, KeyError):
                    self.mostrar_error("No se pudo obtener la tarea.")
            else:
                self.mostrar_info("Informacion", "Seleccione una tarea.")

    def _on_eliminar(self):
        if hasattr(self, '_on_eliminar_cb'):
            sel = self.tree.selection()
            if sel:
                try:
                    item = sel[0]
                    idx = int(self.tree.set(item, "idx"))
                    self._on_eliminar_cb(idx)
                except (ValueError, IndexError, KeyError):
                    self.mostrar_error("No se pudo eliminar la tarea.")
            else:
                self.mostrar_info("Informacion", "Seleccione una tarea.")

    def _on_eliminar_pendientes(self):
        if hasattr(self, '_on_eliminar_pendientes_cb'):
            self._on_eliminar_pendientes_cb()

    def _on_eliminar_completadas(self):
        if hasattr(self, '_on_eliminar_completadas_cb'):
            self._on_eliminar_completadas_cb()

    def _on_eliminar_todas(self):
        if hasattr(self, '_on_eliminar_todas_cb'):
            self._on_eliminar_todas_cb()

    # --- Metodos publicos ---
    def actualizar_lista(self, tareas: list):
        """Actualizacion robusta con indice real en columna oculta"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for i, t in enumerate(tareas):
            estado = "Completada" if t.completada else "Pendiente"
            desc = (t.descripcion[:60] + "..." if len(t.descripcion) > 60 else t.descripcion) or "-"
            self.tree.insert("", "end", values=(
                str(i),           # Indice real (columna oculta)
                estado,           # Estado
                t.titulo,         # Titulo
                desc,             # Descripcion
                t.fecha_limite or "-"  # Fecha
            ))

    def limpiar_campos(self):
        self.entry_titulo.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)
        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_titulo.focus()

    def mostrar_error(self, mensaje: str):
        messagebox.showerror("Error", mensaje)

    def mostrar_info(self, titulo: str, mensaje: str):
        messagebox.showinfo(titulo, mensaje)