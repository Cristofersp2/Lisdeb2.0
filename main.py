# main.py
import tkinter as tk
from views.app_view import AppView
from data.tarea_repository import TareaRepository
from models.tarea import Tarea
import sys
import subprocess
import importlib


class Controlador:
    def __init__(self):
        self.repo = TareaRepository()
        self.root = tk.Tk()
        self.vista = AppView(self.root)

        # Conectar callbacks
        self.vista.set_on_agregar(self.agregar_tarea)
        self.vista.set_on_ordenar(self.ordenar_por_fecha)
        self.vista.set_on_exportar_pdf(self.exportar_a_pdf)
        self.vista.set_on_marcar(self.marcar_completada)
        self.vista.set_on_eliminar(self.eliminar_tarea)
        self.vista.set_on_eliminar_pendientes(self.eliminar_pendientes)
        self.vista.set_on_eliminar_completadas(self.eliminar_completadas)
        self.vista.set_on_eliminar_todas(self.eliminar_todas)

        # Inicializar vista
        self.vista.actualizar_lista(self.repo.tareas)

    def agregar_tarea(self, titulo: str, descripcion: str, fecha: str):
        try:
            if not titulo.strip():
                raise ValueError("El titulo no puede estar vacio.")
            
            if fecha:
                from datetime import datetime
                datetime.strptime(fecha, "%Y-%m-%d")

            tarea = Tarea(titulo=titulo, descripcion=descripcion, fecha_limite=fecha)
            self.repo.agregar(tarea)
            self.vista.actualizar_lista(self.repo.tareas)
            self.vista.limpiar_campos()
            self.vista.mostrar_info("Exito", f"Tarea '{tarea.titulo}' anadida.")

        except ValueError as e:
            self.vista.mostrar_error(f"Entrada invalida:\n{e}")
        except Exception as e:
            self.vista.mostrar_error(f"Error inesperado:\n{e}")

    def ordenar_por_fecha(self, ascendente: bool):
        try:
            self.repo.ordenar_por_fecha(ascendente=ascendente)
            self.vista.actualizar_lista(self.repo.tareas)
            orden = "mas proximas primero" if ascendente else "mas lejanas primero"
            self.vista.mostrar_info("Exito", f"Tareas ordenadas: {orden}.")
        except Exception as e:
            self.vista.mostrar_error(f"Error al ordenar:\n{e}")

    def exportar_a_pdf(self):
        try:
            from utils.pdf_exporter import PDFExporter, REPORTLAB_AVAILABLE
        except ImportError:
            REPORTLAB_AVAILABLE = False

        if not REPORTLAB_AVAILABLE:
            from tkinter import messagebox
            if messagebox.askyesno("Instalar reportlab", 
                                 "El modulo 'reportlab' es necesario para exportar a PDF.\n¿Instalar ahora?"):
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
                    import utils.pdf_exporter
                    importlib.reload(utils.pdf_exporter)
                    from utils.pdf_exporter import PDFExporter, REPORTLAB_AVAILABLE
                    self.vista.mostrar_info("Exito", "reportlab instalado. Vuelva a exportar.")
                except Exception as e:
                    self.vista.mostrar_error(f"Error al instalar:\n{e}")
            return

        if not self.repo.tareas:
            self.vista.mostrar_info("Sin datos", "No hay tareas para exportar.")
            return

        from tkinter import filedialog
        ruta = filedialog.asksaveasfilename(
            title="Guardar informe de tareas",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="Informe_Tareas_EDD.pdf"
        )
        if not ruta:
            return

        try:
            PDFExporter.exportar(self.repo.tareas, ruta)
            self.vista.mostrar_info("Exito", f"Informe PDF guardado:\n{ruta}")
        except Exception as e:
            self.vista.mostrar_error(f"Error al generar PDF:\n{e}")

    def marcar_completada(self, indice: int):
        try:
            if not (0 <= indice < len(self.repo.tareas)):
                raise IndexError("Indice fuera de rango.")
            nuevo_estado = not self.repo.tareas[indice].completada
            self.repo.marcar_completada(indice, nuevo_estado)
            self.vista.actualizar_lista(self.repo.tareas)
        except Exception as e:
            self.vista.mostrar_error(f"Error al marcar:\n{e}")

    def eliminar_tarea(self, indice: int):
        try:
            if not (0 <= indice < len(self.repo.tareas)):
                raise IndexError("Indice fuera de rango.")
            
            tarea = self.repo.tareas[indice]
            from tkinter import messagebox
            if messagebox.askyesno("Confirmar", f"Eliminar tarea '{tarea.titulo}'?"):
                self.repo.eliminar_por_indice(indice)
                self.vista.actualizar_lista(self.repo.tareas)
                self.vista.mostrar_info("Exito", f"Tarea '{tarea.titulo}' eliminada.")
        except Exception as e:
            self.vista.mostrar_error(f"Error al eliminar:\n{e}")

    def eliminar_pendientes(self):
        try:
            pendientes = [t for t in self.repo.tareas if not t.completada]
            if not pendientes:
                self.vista.mostrar_info("Informacion", "No hay tareas pendientes.")
                return

            mensaje = f"Eliminar {len(pendientes)} tareas pendientes?"
            if len(pendientes) <= 5:
                detalles = "\n".join(f"- {t.titulo}" for t in pendientes)
                mensaje += f"\n\n{detalles}"
            else:
                mensaje += f"\n\nLas primeras 5:\n" + "\n".join(f"- {t.titulo}" for t in pendientes[:5])

            from tkinter import messagebox
            if messagebox.askyesno("Confirmar", mensaje):
                self.repo._tareas = [t for t in self.repo.tareas if t.completada]
                self.repo.guardar_en_json()
                self.vista.actualizar_lista(self.repo.tareas)
                self.vista.mostrar_info("Exito", f"{len(pendientes)} tareas pendientes eliminadas.")
        except Exception as e:
            self.vista.mostrar_error(f"Error: {str(e)}")

    def eliminar_completadas(self):
        try:
            completadas = [t for t in self.repo.tareas if t.completada]
            if not completadas:
                self.vista.mostrar_info("Informacion", "No hay tareas completadas.")
                return

            mensaje = f"Eliminar {len(completadas)} tareas completadas?"
            if len(completadas) <= 5:
                detalles = "\n".join(f"- {t.titulo}" for t in completadas)
                mensaje += f"\n\n{detalles}"
            else:
                mensaje += f"\n\nLas primeras 5:\n" + "\n".join(f"- {t.titulo}" for t in completadas[:5])

            from tkinter import messagebox
            if messagebox.askyesno("Confirmar", mensaje):
                self.repo._tareas = [t for t in self.repo.tareas if not t.completada]
                self.repo.guardar_en_json()
                self.vista.actualizar_lista(self.repo.tareas)
                self.vista.mostrar_info("Exito", f"{len(completadas)} tareas completadas eliminadas.")
        except Exception as e:
            self.vista.mostrar_error(f"Error: {str(e)}")

    def eliminar_todas(self):
        try:
            if not self.repo.tareas:
                self.vista.mostrar_info("Informacion", "No hay tareas para eliminar.")
                return

            from tkinter import messagebox
            if messagebox.askyesno("Confirmar", f"Eliminar TODAS las {len(self.repo.tareas)} tareas?"):
                self.repo._tareas.clear()
                self.repo.guardar_en_json()
                self.vista.actualizar_lista(self.repo.tareas)
                self.vista.mostrar_info("Exito", "Todas las tareas eliminadas.")
        except Exception as e:
            self.vista.mostrar_error(f"Error: {str(e)}")

    def ejecutar(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = Controlador()
    app.ejecutar()