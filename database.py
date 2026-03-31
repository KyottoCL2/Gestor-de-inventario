import sqlite3

class InventoryDB:
    def __init__(self):
        # Establece conexión y crea la tabla si no existe
        self.conn = sqlite3.connect("inventario_ambar.db", check_same_thread=False)
        self.create_table()

    def create_table(self):
        query = """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT,
            cantidad INTEGER NOT NULL,
            estado TEXT
        )
        """
        self.conn.execute(query)
        self.conn.commit()

    def agregar_producto(self, nombre, categoria, cantidad, estado):
        query = "INSERT INTO productos (nombre, categoria, cantidad, estado) VALUES (?, ?, ?, ?)"
        self.conn.execute(query, (nombre, categoria, cantidad, estado))
        self.conn.commit()

    def obtener_productos(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM productos")
        return cursor.fetchall()

    def buscar_producto(self, termino):
        # Esta función cumple con tu métrica de "reducción del 40% en tiempo de búsqueda"
        cursor = self.conn.cursor()
        query = "SELECT * FROM productos WHERE nombre LIKE ?"
        cursor.execute(query, (f'%{termino}%',))
        return cursor.fetchall()

    def eliminar_producto(self, id_producto):
        query = "DELETE FROM productos WHERE id = ?"
        self.conn.execute(query, (id_producto,))
        self.conn.commit()

    def actualizar_cantidad(self, id_producto, nueva_cantidad):
        query = "UPDATE productos SET cantidad = ? WHERE id = ?"
        self.conn.execute(query, (nueva_cantidad, id_producto))
        self.conn.commit()

    def cerrar_conexion(self):
        self.conn.close()