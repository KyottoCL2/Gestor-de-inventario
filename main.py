import flet as ft
from database import InventoryDB

def main(page: ft.Page):
    # Configuración de la ventana (Interfaz Moderna)
    page.title = "AMBAR S.A. - Control de Activos e Inventario"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20
    if hasattr(page, 'window'):
        page.window.width = 800
        page.window.height = 700
    
    # Inicializar Base de Datos (POO y SQL)
    db = InventoryDB()

    # Campos de entrada para el modal
    txt_nombre = ft.TextField(label="Nombre del Insumo", expand=True)
    
    # Categoría ahora es seleccionable
    txt_categoria = ft.Dropdown(
        label="Categoría",
        expand=True,
        options=[
            ft.dropdown.Option("Minería"),
            ft.dropdown.Option("Refinería"),
            ft.dropdown.Option("Logística"),
            ft.dropdown.Option("Mantenimiento"),
        ],
    )
    
    txt_cantidad = ft.TextField(label="Cantidad", width=150, keyboard_type=ft.KeyboardType.NUMBER)
    
    txt_estado = ft.Dropdown(
        label="Estado del Activo",
        width=200,
        options=[
            ft.dropdown.Option("Disponible"),
            ft.dropdown.Option("En Uso"),
            ft.dropdown.Option("Mantenimiento"),
        ],
    )

    # Tabla de datos
    data_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("Nombre")),
            ft.DataColumn(ft.Text("Categoría")),
            ft.DataColumn(ft.Text("Cantidad")),
            ft.DataColumn(ft.Text("Estado")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[],
    )

    def accion_reducir(e):
        id_prod = e.control.data["id"]
        cant = e.control.data["cant"]
        if cant > 0:
            db.actualizar_cantidad(id_prod, cant - 1)
            if txt_buscar.value:
                cargar_datos(db.buscar_producto(txt_buscar.value))
            else:
                cargar_datos()
        else:
            # Si cant es 0 y se presiona "-", pedir confirmación para eliminar
            def confirmar_eliminacion(ev):
                db.eliminar_producto(id_prod)
                dlg_eliminar.open = False
                page.update()
                if txt_buscar.value:
                    cargar_datos(db.buscar_producto(txt_buscar.value))
                else:
                    cargar_datos()
                mostrar_mensaje("Producto eliminado exitosamente.")
                
            def cancelar_eliminacion(ev):
                dlg_eliminar.open = False
                page.update()

            dlg_eliminar = ft.AlertDialog(
                title=ft.Text("Confirmación"),
                content=ft.Text("¿SEGURO QUIERE ELIMINAR EL PRODUCTO?"),
                actions=[
                    ft.TextButton("Sí", on_click=confirmar_eliminacion, style=ft.ButtonStyle(color=ft.Colors.RED)),
                    ft.TextButton("No", on_click=cancelar_eliminacion)
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            
            page.overlay.append(dlg_eliminar)
            dlg_eliminar.open = True
            page.update()

    def accion_aumentar(e):
        id_prod = e.control.data["id"]
        cant = e.control.data["cant"]
        db.actualizar_cantidad(id_prod, cant + 1)
        if txt_buscar.value:
             cargar_datos(db.buscar_producto(txt_buscar.value))
        else:
             cargar_datos()

    def cargar_datos(lista_productos=None):
        # Limpia y recarga la tabla desde SQLite o lista provista
        data_table.rows.clear()
        
        productos = lista_productos if lista_productos is not None else db.obtener_productos()
        
        for p in productos:
            id_prod = p[0]
            cant = p[3]
            acciones = ft.Row([
                ft.IconButton(icon=ft.Icons.REMOVE, icon_color="red", data={"id": id_prod, "cant": cant}, on_click=accion_reducir),
                ft.IconButton(icon=ft.Icons.ADD, icon_color="green", data={"id": id_prod, "cant": cant}, on_click=accion_aumentar)
            ], tight=True, spacing=0)
            data_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(p[0]))),
                        ft.DataCell(ft.Text(p[1])),
                        ft.DataCell(ft.Text(p[2])),
                        ft.DataCell(ft.Text(str(p[3]))),
                        ft.DataCell(ft.Text(p[4])),
                        ft.DataCell(acciones),
                    ]
                )
            )
        page.update()

    def mostrar_mensaje(texto):
        sb = ft.SnackBar(content=ft.Text(texto))
        try:
            page.overlay.append(sb)
            sb.open = True
        except Exception:
            page.snack_bar = sb
            sb.open = True
        page.update()

    def guardar_producto(e):
        # Lógica de Backend en Python
        if txt_nombre.value and txt_cantidad.value and txt_categoria.value and txt_estado.value:
            try:
                cantidad_int = int(txt_cantidad.value)
            except ValueError:
                mostrar_mensaje("La cantidad debe ser un número entero.")
                return

            db.agregar_producto(
                txt_nombre.value, 
                txt_categoria.value, 
                cantidad_int, 
                txt_estado.value
            )
            # Limpiar campos
            txt_nombre.value = ""
            txt_categoria.value = None
            txt_cantidad.value = ""
            txt_estado.value = None
            
            # Cerrar el diálogo y recargar datos
            dlg_agregar.open = False
            cargar_datos()
            mostrar_mensaje("Activo registrado con éxito")
        else:
            mostrar_mensaje("Por favor, llena todos los campos.")

    def cancelar_dialogo(e):
        dlg_agregar.open = False
        page.update()

    # Modal para agregar productos
    dlg_agregar = ft.AlertDialog(
        title=ft.Text("Agregar Nuevo Producto"),
        content=ft.Column([
            txt_nombre,
            txt_categoria,
            ft.Row([txt_cantidad, txt_estado])
        ], tight=True),
        actions=[
            ft.TextButton("Cancelar", on_click=cancelar_dialogo),
            ft.ElevatedButton("Guardar", on_click=guardar_producto, style=ft.ButtonStyle(color=ft.Colors.BLUE_200))
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    def abrir_modal_agregar(e):
        if dlg_agregar not in page.overlay:
            page.overlay.append(dlg_agregar)
        dlg_agregar.open = True
        page.update()

    # Botones y Eventos de la barra superior
    def buscar_cambio(e):
        termino = txt_buscar.value
        if termino:
            resultados = db.buscar_producto(termino)
            cargar_datos(resultados)
        else:
            cargar_datos()

    btn_agregar = ft.ElevatedButton(
        "+ Agregar Producto",
        color=ft.Colors.WHITE,
        style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_800),
        tooltip="Abre el menú para registrar un nuevo activo",
        on_click=abrir_modal_agregar
    )

    txt_buscar = ft.TextField(
        label="Buscar producto existente...",
        prefix_icon=ft.Icons.SEARCH,
        expand=True,
        on_change=buscar_cambio
    )

    # Construcción de la UI
    page.add(
        ft.Row([ft.Text("Gestión de Inventario Industrial", size=30, weight="bold")]),
        ft.Divider(),
        ft.Row([txt_buscar, btn_agregar]),
        ft.Divider(),
        ft.Column([ft.Text("Listado de Activos en Planta", size=20), data_table], scroll=ft.ScrollMode.ALWAYS, expand=True)
    )

    # Carga inicial
    cargar_datos()

# Iniciar App
ft.app(main)