"""Interfaz gráfica de Viajes Aventura, implementada con Tkinter."""

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.conexion import conectar
from src.dominio.destino import Destino
from src.dominio.paquete import validar_paquete
from src.dominio.reserva import Reserva
from src.repositorios import destino_repo, paquete_repo, reserva_repo
from src.seguridad.autenticacion import iniciar_sesion, registrar


def precio_formateado(valor) -> str:
    """Muestra un monto con separador de miles."""
    return f"${valor:,.0f}".replace(",", ".")


class VentanaAgencia:
    """Coordina las pantallas de acceso y las opciones de cada rol."""

    def __init__(self, root: tk.Tk) -> None:
        """Configura la ventana principal y muestra el inicio de sesión."""
        self.root = root
        self.usuario = None
        self.root.title("Viajes Aventura")
        self.root.geometry("1000x680")
        self.root.minsize(820, 560)
        self._configurar_estilo()
        self.mostrar_login()

    def _configurar_estilo(self) -> None:
        """Aplica estilos legibles a los controles de la aplicación."""
        estilo = ttk.Style(self.root)
        if "vista" in estilo.theme_names():
            estilo.theme_use("vista")
        estilo.configure("Titulo.TLabel", font=("Segoe UI", 23, "bold"), foreground="#17324d")
        estilo.configure("Subtitulo.TLabel", font=("Segoe UI", 11), foreground="#526579")
        estilo.configure("Seccion.TLabel", font=("Segoe UI", 15, "bold"), foreground="#17324d")
        estilo.configure("Accion.TButton", padding=(12, 8))
        estilo.configure("Treeview", rowheight=27)
        estilo.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _limpiar(self) -> None:
        """Retira la pantalla actual."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def mostrar_login(self) -> None:
        """Muestra el formulario de inicio de sesión."""
        self._limpiar()
        contenedor = ttk.Frame(self.root, padding=35)
        contenedor.place(relx=0.5, rely=0.48, anchor="center")

        ttk.Label(contenedor, text="Viajes Aventura", style="Titulo.TLabel").pack(pady=(0, 6))
        ttk.Label(
            contenedor,
            text="Gestiona destinos, paquetes y reservas",
            style="Subtitulo.TLabel",
        ).pack(pady=(0, 25))

        tarjeta = ttk.LabelFrame(contenedor, text="Iniciar sesión", padding=22)
        tarjeta.pack(fill="x")
        ttk.Label(tarjeta, text="Correo electrónico").grid(row=0, column=0, sticky="w", pady=(0, 5))
        self.email_var = tk.StringVar()
        email = ttk.Entry(tarjeta, textvariable=self.email_var, width=38)
        email.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        ttk.Label(tarjeta, text="Contraseña").grid(row=2, column=0, sticky="w", pady=(0, 5))
        self.clave_var = tk.StringVar()
        clave = ttk.Entry(tarjeta, textvariable=self.clave_var, show="*", width=38)
        clave.grid(row=3, column=0, sticky="ew", pady=(0, 17))
        tarjeta.columnconfigure(0, weight=1)

        ttk.Button(
            tarjeta, text="Ingresar", style="Accion.TButton", command=self._iniciar_sesion
        ).grid(row=4, column=0, sticky="ew")
        ttk.Button(
            contenedor, text="Crear cuenta de cliente", command=self._mostrar_registro
        ).pack(fill="x", pady=(14, 0))
        clave.bind("<Return>", lambda _evento: self._iniciar_sesion())
        email.focus_set()

    def _iniciar_sesion(self) -> None:
        """Autentica al usuario y abre las opciones de su rol."""
        conexion = conectar()
        try:
            self.usuario = iniciar_sesion(
                conexion, self.email_var.get(), self.clave_var.get()
            )
        except ValueError as error:
            messagebox.showerror("No se pudo iniciar sesión", str(error), parent=self.root)
            return
        finally:
            conexion.close()
        self.mostrar_inicio()

    def _mostrar_registro(self) -> None:
        """Abre el formulario para registrar una cuenta de cliente."""
        ventana = tk.Toplevel(self.root)
        ventana.title("Crear cuenta")
        ventana.resizable(False, False)
        ventana.transient(self.root)
        ventana.grab_set()
        cuerpo = ttk.Frame(ventana, padding=22)
        cuerpo.pack(fill="both", expand=True)
        variables = {
            "nombre": tk.StringVar(),
            "email": tk.StringVar(),
            "clave": tk.StringVar(),
        }
        for fila, (campo, etiqueta) in enumerate(
            (("nombre", "Nombre"), ("email", "Correo electrónico"), ("clave", "Contraseña"))
        ):
            ttk.Label(cuerpo, text=etiqueta).grid(row=fila * 2, column=0, sticky="w", pady=(4, 3))
            ttk.Entry(
                cuerpo,
                textvariable=variables[campo],
                width=38,
                show="*" if campo == "clave" else "",
            ).grid(row=fila * 2 + 1, column=0, sticky="ew", pady=(0, 8))

        def guardar() -> None:
            """Valida y guarda la nueva cuenta."""
            conexion = conectar()
            try:
                registrar(
                    conexion,
                    variables["nombre"].get(),
                    variables["email"].get(),
                    variables["clave"].get(),
                )
                conexion.commit()
            except (ValueError, sqlite3.Error) as error:
                conexion.rollback()
                messagebox.showerror("No se pudo registrar", str(error), parent=ventana)
                return
            finally:
                conexion.close()
            messagebox.showinfo(
                "Cuenta creada", "Ya puedes iniciar sesión con tu cuenta.", parent=ventana
            )
            ventana.destroy()

        ttk.Button(cuerpo, text="Crear cuenta", command=guardar).grid(
            row=6, column=0, sticky="ew", pady=(8, 0)
        )
        cuerpo.columnconfigure(0, weight=1)

    def mostrar_inicio(self) -> None:
        """Construye el menú principal según los permisos del usuario."""
        self._limpiar()
        cabecera = ttk.Frame(self.root, padding=(22, 18))
        cabecera.pack(fill="x")
        ttk.Label(cabecera, text="Viajes Aventura", style="Titulo.TLabel").pack(side="left")
        ttk.Label(
            cabecera,
            text=f"{self.usuario.nombre} · {self.usuario.rol.title()}",
            style="Subtitulo.TLabel",
        ).pack(side="left", padx=20, pady=(8, 0))
        ttk.Button(cabecera, text="Cerrar sesión", command=self._cerrar_sesion).pack(side="right")

        self.pestanas = ttk.Notebook(self.root)
        self.pestanas.pack(fill="both", expand=True, padx=22, pady=(0, 22))
        if self.usuario.puede_gestionar_destinos():
            self._crear_pestana_destinos()
        self._crear_pestana_paquetes()
        if self.usuario.rol == "cliente":
            self._crear_pestana_reservas()

    def _cerrar_sesion(self) -> None:
        """Vuelve a la pantalla de acceso."""
        self.usuario = None
        self.mostrar_login()

    def _crear_arbol(
        self, padre, columnas: tuple[tuple[str, str, int], ...]
    ) -> ttk.Treeview:
        """Crea una tabla con encabezados y barra de desplazamiento."""
        marco = ttk.Frame(padre)
        marco.pack(fill="both", expand=True, pady=(10, 12))
        nombres = [columna[0] for columna in columnas]
        tabla = ttk.Treeview(marco, columns=nombres, show="headings", selectmode="browse")
        for nombre, encabezado, ancho in columnas:
            tabla.heading(nombre, text=encabezado)
            tabla.column(nombre, width=ancho, minwidth=70, anchor="w")
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return tabla

    def _seleccion_id(self, tabla: ttk.Treeview) -> int | None:
        """Obtiene el ID de la fila seleccionada, si existe."""
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Selecciona un registro", "Elige una fila de la tabla.", parent=self.root)
            return None
        return int(tabla.item(seleccion[0], "values")[0])

    def _crear_pestana_destinos(self) -> None:
        """Añade la gestión CRUD de destinos para administración."""
        pagina = ttk.Frame(self.pestanas, padding=18)
        self.pestanas.add(pagina, text="Destinos")
        ttk.Label(pagina, text="Destinos turísticos", style="Seccion.TLabel").pack(anchor="w")
        self.destinos_tabla = self._crear_arbol(
            pagina,
            (
                ("id", "ID", 65),
                ("nombre", "Nombre", 190),
                ("pais", "País", 145),
                ("descripcion", "Descripción", 330),
                ("precio", "Precio", 120),
            ),
        )
        acciones = ttk.Frame(pagina)
        acciones.pack(fill="x")
        ttk.Button(acciones, text="Nuevo destino", command=self._formulario_destino).pack(side="left")
        ttk.Button(
            acciones, text="Editar seleccionado", command=self._editar_destino
        ).pack(side="left", padx=8)
        ttk.Button(
            acciones, text="Eliminar seleccionado", command=self._eliminar_destino
        ).pack(side="left")
        ttk.Button(
            acciones, text="Actualizar lista", command=self._actualizar_destinos
        ).pack(side="right")
        self._actualizar_destinos()

    def _actualizar_destinos(self) -> list[sqlite3.Row]:
        """Carga los destinos desde SQLite y actualiza su tabla."""
        conexion = conectar()
        try:
            destinos = destino_repo.listar(conexion)
        finally:
            conexion.close()
        self.destinos_tabla.delete(*self.destinos_tabla.get_children())
        for destino in destinos:
            self.destinos_tabla.insert(
                "",
                "end",
                values=(
                    destino["id"],
                    destino["nombre"],
                    destino["pais"],
                    destino["descripcion"],
                    precio_formateado(destino["precio"]),
                ),
            )
        return destinos

    def _formulario_destino(self, actual: dict | None = None) -> None:
        """Abre un formulario de creación o edición de destino."""
        ventana = tk.Toplevel(self.root)
        ventana.title("Editar destino" if actual else "Nuevo destino")
        ventana.resizable(False, False)
        ventana.transient(self.root)
        ventana.grab_set()
        cuerpo = ttk.Frame(ventana, padding=22)
        cuerpo.pack(fill="both", expand=True)
        campos = (
            ("nombre", "Nombre"),
            ("pais", "País"),
            ("descripcion", "Descripción"),
            ("precio", "Precio"),
        )
        variables = {}
        for fila, (campo, etiqueta) in enumerate(campos):
            ttk.Label(cuerpo, text=etiqueta).grid(row=fila * 2, column=0, sticky="w", pady=(4, 3))
            inicial = str(actual[campo]) if actual else ""
            variables[campo] = tk.StringVar(value=inicial)
            ttk.Entry(cuerpo, textvariable=variables[campo], width=42).grid(
                row=fila * 2 + 1, column=0, sticky="ew", pady=(0, 8)
            )

        def guardar() -> None:
            """Valida y persiste el destino del formulario."""
            try:
                destino = Destino(
                    nombre=variables["nombre"].get(),
                    pais=variables["pais"].get(),
                    descripcion=variables["descripcion"].get(),
                    precio=variables["precio"].get(),
                    id=int(actual["id"]) if actual else None,
                )
                conexion = conectar()
                try:
                    if actual:
                        destino_repo.actualizar(
                            conexion,
                            int(actual["id"]),
                            destino.nombre,
                            destino.pais,
                            destino.descripcion,
                            destino.precio,
                        )
                    else:
                        destino_repo.crear(
                            conexion,
                            destino.nombre,
                            destino.pais,
                            destino.descripcion,
                            destino.precio,
                        )
                finally:
                    conexion.close()
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("No se pudo guardar", str(error), parent=ventana)
                return
            ventana.destroy()
            self._actualizar_destinos()
            self._actualizar_paquetes()

        ttk.Button(
            cuerpo, text="Guardar", style="Accion.TButton", command=guardar
        ).grid(row=8, column=0, sticky="ew", pady=(8, 0))
        cuerpo.columnconfigure(0, weight=1)

    def _editar_destino(self) -> None:
        """Abre el formulario con los datos del destino seleccionado."""
        id_destino = self._seleccion_id(self.destinos_tabla)
        if id_destino is None:
            return
        conexion = conectar()
        try:
            fila = destino_repo.buscar_por_id(conexion, id_destino)
        finally:
            conexion.close()
        if fila is None:
            messagebox.showerror("Destino no encontrado", "Actualiza la lista e inténtalo de nuevo.")
            return
        self._formulario_destino(dict(fila))

    def _eliminar_destino(self) -> None:
        """Elimina el destino seleccionado si no pertenece a un paquete."""
        id_destino = self._seleccion_id(self.destinos_tabla)
        if id_destino is None:
            return
        if not messagebox.askyesno(
            "Eliminar destino",
            "¿Seguro que quieres eliminar este destino?",
            parent=self.root,
        ):
            return
        conexion = conectar()
        try:
            destino_repo.eliminar(conexion, id_destino)
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("No se pudo eliminar", str(error), parent=self.root)
        else:
            self._actualizar_destinos()
        finally:
            conexion.close()
        self._actualizar_paquetes()

    def _crear_pestana_paquetes(self) -> None:
        """Añade la consulta de paquetes y opciones del rol."""
        pagina = ttk.Frame(self.pestanas, padding=18)
        self.pestanas.add(pagina, text="Paquetes")
        ttk.Label(pagina, text="Paquetes turísticos", style="Seccion.TLabel").pack(anchor="w")
        self.paquetes_tabla = self._crear_arbol(
            pagina,
            (
                ("id", "ID", 55),
                ("nombre", "Paquete", 160),
                ("fechas", "Fechas", 165),
                ("destinos", "Destinos incluidos", 260),
                ("costo", "Costo", 115),
                ("cupos", "Disponibilidad", 125),
            ),
        )
        acciones = ttk.Frame(pagina)
        acciones.pack(fill="x")
        if self.usuario.puede_gestionar_paquetes():
            ttk.Button(
                acciones, text="Crear paquete", command=self._formulario_paquete
            ).pack(side="left")
            ttk.Button(
                acciones,
                text="Actualizar destinos",
                command=self._actualizar_destinos_paquete,
            ).pack(side="left", padx=8)
        else:
            ttk.Button(
                acciones, text="Reservar seleccionado", command=self._reservar
            ).pack(side="left")
        ttk.Button(
            acciones, text="Actualizar lista", command=self._actualizar_paquetes
        ).pack(side="right")
        self._actualizar_paquetes()

    def _actualizar_paquetes(self) -> list[dict]:
        """Carga los paquetes con su costo y disponibilidad calculados."""
        conexion = conectar()
        try:
            paquetes = paquete_repo.listar(conexion)
        finally:
            conexion.close()
        self.paquetes_tabla.delete(*self.paquetes_tabla.get_children())
        for paquete in paquetes:
            cupos = int(paquete["cupos"])
            disponibilidad = f"{cupos} cupos" if cupos else "Agotado"
            self.paquetes_tabla.insert(
                "",
                "end",
                values=(
                    paquete["id"],
                    paquete["nombre"],
                    f"{paquete['fecha_inicio']} a {paquete['fecha_termino']}",
                    paquete["destinos"] or "Sin destinos",
                    precio_formateado(paquete["costo"]),
                    disponibilidad,
                ),
            )
        return paquetes

    def _destinos_disponibles(self) -> list[sqlite3.Row]:
        """Obtiene los destinos para elegirlos en un paquete."""
        conexion = conectar()
        try:
            return destino_repo.listar(conexion)
        finally:
            conexion.close()

    def _selector_destinos(
        self, padre, destinos: list[sqlite3.Row]
    ) -> tuple[tk.Listbox, list[sqlite3.Row]]:
        """Crea una lista de selección múltiple de destinos."""
        ttk.Label(padre, text="Destinos (puedes seleccionar varios)").pack(anchor="w", pady=(8, 4))
        contenedor = ttk.Frame(padre)
        contenedor.pack(fill="both", expand=True, pady=(0, 8))
        lista = tk.Listbox(
            contenedor,
            selectmode=tk.MULTIPLE,
            exportselection=False,
            height=min(max(len(destinos), 3), 7),
        )
        barra = ttk.Scrollbar(contenedor, orient="vertical", command=lista.yview)
        lista.configure(yscrollcommand=barra.set)
        lista.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        for destino in destinos:
            lista.insert(
                "end",
                f"{destino['id']} · {destino['nombre']} ({destino['pais']}) · "
                f"{precio_formateado(destino['precio'])}",
            )
        return lista, destinos

    def _formulario_paquete(self) -> None:
        """Abre el formulario para crear un paquete y asociarle destinos."""
        destinos = self._destinos_disponibles()
        if not destinos:
            messagebox.showwarning(
                "Faltan destinos",
                "Primero registra al menos un destino para crear un paquete.",
                parent=self.root,
            )
            return
        ventana = tk.Toplevel(self.root)
        ventana.title("Crear paquete")
        ventana.geometry("510x590")
        ventana.minsize(460, 520)
        ventana.transient(self.root)
        ventana.grab_set()
        cuerpo = ttk.Frame(ventana, padding=18)
        cuerpo.pack(fill="both", expand=True)
        ttk.Label(cuerpo, text="Nuevo paquete", style="Seccion.TLabel").pack(anchor="w", pady=(0, 8))
        variables = {
            "nombre": tk.StringVar(),
            "inicio": tk.StringVar(),
            "termino": tk.StringVar(),
            "cupos": tk.StringVar(),
        }
        for campo, etiqueta, ejemplo in (
            ("nombre", "Nombre", ""),
            ("inicio", "Fecha de inicio (AAAA-MM-DD)", ""),
            ("termino", "Fecha de término (AAAA-MM-DD)", ""),
            ("cupos", "Cupos", "10"),
        ):
            ttk.Label(cuerpo, text=etiqueta).pack(anchor="w", pady=(5, 2))
            entry = ttk.Entry(cuerpo, textvariable=variables[campo])
            entry.pack(fill="x")
            if ejemplo:
                entry.insert(0, ejemplo)

        lista, opciones = self._selector_destinos(cuerpo, destinos)

        def guardar() -> None:
            """Valida y guarda el paquete con sus destinos."""
            seleccion = [opciones[i] for i in lista.curselection()]
            ids = [int(destino["id"]) for destino in seleccion]
            cupos_txt = variables["cupos"].get().strip()
            if not cupos_txt.isdecimal():
                messagebox.showerror(
                    "Cupos inválidos",
                    "Los cupos deben ser un número entero mayor que cero.",
                    parent=ventana,
                )
                return
            nombre = variables["nombre"].get().strip()
            inicio = variables["inicio"].get().strip()
            termino = variables["termino"].get().strip()
            try:
                validar_paquete(nombre, inicio, termino, int(cupos_txt), ids)
                conexion = conectar()
                try:
                    paquete_repo.crear(
                        conexion, nombre, inicio, termino, int(cupos_txt), ids
                    )
                finally:
                    conexion.close()
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("No se pudo crear", str(error), parent=ventana)
                return
            ventana.destroy()
            self._actualizar_paquetes()
            messagebox.showinfo("Paquete creado", "El costo se calculará al consultar la lista.")
        ttk.Button(
            cuerpo, text="Guardar paquete", style="Accion.TButton", command=guardar
        ).pack(fill="x", pady=(8, 0))

    def _actualizar_destinos_paquete(self) -> None:
        """Reemplaza los destinos asociados al paquete seleccionado."""
        id_paquete = self._seleccion_id(self.paquetes_tabla)
        if id_paquete is None:
            return
        destinos = self._destinos_disponibles()
        if not destinos:
            messagebox.showwarning("Faltan destinos", "Registra al menos un destino.")
            return
        conexion = conectar()
        try:
            vinculados = set(paquete_repo.listar_ids_destinos(conexion, id_paquete))
        finally:
            conexion.close()

        ventana = tk.Toplevel(self.root)
        ventana.title("Actualizar destinos del paquete")
        ventana.geometry("510x520")
        ventana.transient(self.root)
        ventana.grab_set()
        cuerpo = ttk.Frame(ventana, padding=18)
        cuerpo.pack(fill="both", expand=True)
        ttk.Label(
            cuerpo,
            text=f"Destinos del paquete {id_paquete}",
            style="Seccion.TLabel",
        ).pack(anchor="w", pady=(0, 8))
        lista, opciones = self._selector_destinos(cuerpo, destinos)
        for indice, destino in enumerate(opciones):
            if int(destino["id"]) in vinculados:
                lista.selection_set(indice)

        def guardar() -> None:
            """Guarda la selección y recalcula el costo en la siguiente consulta."""
            seleccion = [opciones[i] for i in lista.curselection()]
            ids = [int(destino["id"]) for destino in seleccion]
            conexion = conectar()
            try:
                paquete_repo.actualizar_destinos(conexion, id_paquete, ids)
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror(
                    "No se pudo actualizar", str(error), parent=ventana
                )
                return
            finally:
                conexion.close()
            ventana.destroy()
            self._actualizar_paquetes()
            messagebox.showinfo(
                "Paquete actualizado",
                "Sus destinos y costo se actualizaron correctamente.",
                parent=self.root,
            )
        ttk.Button(
            cuerpo, text="Guardar destinos", style="Accion.TButton", command=guardar
        ).pack(fill="x", pady=(8, 0))

    def _reservar(self) -> None:
        """Registra una reserva para el cliente autenticado."""
        id_paquete = self._seleccion_id(self.paquetes_tabla)
        if id_paquete is None:
            return
        conexion = conectar()
        try:
            reserva_repo.crear(
                conexion,
                Reserva(id_cliente=int(self.usuario.id), id_paquete=id_paquete),
            )
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("No se pudo reservar", str(error), parent=self.root)
            return
        finally:
            conexion.close()
        self._actualizar_paquetes()
        if hasattr(self, "reservas_tabla"):
            self._actualizar_reservas()
        messagebox.showinfo("Reserva creada", "Tu reserva se registró correctamente.")

    def _crear_pestana_reservas(self) -> None:
        """Añade el historial privado del cliente autenticado."""
        pagina = ttk.Frame(self.pestanas, padding=18)
        self.pestanas.add(pagina, text="Mis reservas")
        ttk.Label(pagina, text="Historial de reservas", style="Seccion.TLabel").pack(anchor="w")
        self.reservas_tabla = self._crear_arbol(
            pagina,
            (
                ("id", "ID", 65),
                ("paquete", "Paquete", 190),
                ("fechas", "Fechas del viaje", 190),
                ("fecha", "Fecha de reserva", 170),
                ("estado", "Estado", 120),
            ),
        )
        ttk.Button(
            pagina, text="Actualizar historial", command=self._actualizar_reservas
        ).pack(anchor="e")
        self._actualizar_reservas()

    def _actualizar_reservas(self) -> None:
        """Carga únicamente las reservas del usuario actual."""
        conexion = conectar()
        try:
            reservas = reserva_repo.listar_por_cliente(
                conexion, int(self.usuario.id)
            )
        finally:
            conexion.close()
        self.reservas_tabla.delete(*self.reservas_tabla.get_children())
        for reserva in reservas:
            self.reservas_tabla.insert(
                "",
                "end",
                values=(
                    reserva["id"],
                    reserva["paquete"],
                    f"{reserva['fecha_inicio']} a {reserva['fecha_termino']}",
                    reserva["fecha"],
                    reserva["estado"].title(),
                ),
            )


def iniciar_ventana() -> None:
    """Inicia el bucle de eventos de la interfaz gráfica."""
    root = tk.Tk()
    VentanaAgencia(root)
    root.mainloop()
