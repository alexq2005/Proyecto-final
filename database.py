import sqlite3
from colorama import Fore

DB_NAME = "Inventario.db"

def print_message_error(message):
    """Imprime un mensaje de error estandarizado."""
    print(f"{Fore.RED}🚨 {message}")

def inicializar_base_de_datos():
    """Crea las tablas necesarias y migra bases de datos antiguas."""
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()

            # Crear tabla de productos
            query_sql = """
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    cantidad INTEGER NOT NULL,
                    precio REAL NOT NULL,
                    descripcion TEXT,
                    stock_minimo INTEGER NOT NULL DEFAULT 5,
                    stock_maximo INTEGER NOT NULL DEFAULT 50
                )
            """
            cursor.execute(query_sql)

            # Crear tabla de configuración
            config_sql = """
                CREATE TABLE IF NOT EXISTS configuracion (
                    clave TEXT PRIMARY KEY,
                    valor TEXT NOT NULL
                )
            """
            cursor.execute(config_sql)

            # Migración: Agregar columnas si no existen (para bases de datos antiguas)
            cursor.execute("PRAGMA table_info(productos)")
            columnas_existentes = [columna[1] for columna in cursor.fetchall()]

            if 'stock_minimo' not in columnas_existentes:
                cursor.execute("ALTER TABLE productos ADD COLUMN stock_minimo INTEGER NOT NULL DEFAULT 5")
                print(f"{Fore.YELLOW}⚙️ Migración: Columna 'stock_minimo' agregada.")

            if 'stock_maximo' not in columnas_existentes:
                cursor.execute("ALTER TABLE productos ADD COLUMN stock_maximo INTEGER NOT NULL DEFAULT 50")
                print(f"{Fore.YELLOW}⚙️ Migración: Columna 'stock_maximo' agregada.")

            if 'descripcion' not in columnas_existentes:
                cursor.execute("ALTER TABLE productos ADD COLUMN descripcion TEXT")
                print(f"{Fore.YELLOW}⚙️ Migración: Columna 'descripcion' agregada.")

            connection.commit()
        except sqlite3.Error as e:
            print_message_error(f"Error al crear la tabla: {e}")

def insertar_producto(nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo):
    """Inserta un nuevo producto en la base de datos con umbrales de stock y descripción."""
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            query_sql = "INSERT INTO productos (nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo) VALUES (?, ?, ?, ?, ?, ?)"
            params = (nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo)
            cursor.execute(query_sql, params)
            connection.commit()
            return True
        except sqlite3.Error as e:
            print_message_error(f"Error en la base de datos al insertar: {e}")
            return False

def seleccionar_todos_los_productos():
    """Obtiene todos los productos de la base de datos."""
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM productos")
        return cursor.fetchall()

def seleccionar_productos_por_nombre(nombre):
    """Busca productos por nombre."""
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE nombre LIKE ?"
        params = (f'%{nombre}%',)
        cursor.execute(query_sql, params)
        return cursor.fetchall()

def seleccionar_producto_por_id(id_producto):
    """Obtiene unúnico producto por su ID."""
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE id = ?"
        params = (id_producto,)
        cursor.execute(query_sql, params)
        return cursor.fetchone()

def eliminar_producto_por_id(id_producto):
    """Elimina un producto por su ID."""
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            query_sql = "DELETE FROM productos WHERE id = ?"
            params = (id_producto,)
            cursor.execute(query_sql, params)
            connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            print_message_error(f"Error al eliminar producto: {e}")
            return False

def eliminar_producto_por_nombre(nombre_producto):
    """Elimina un producto por su nombre."""
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            query_sql = "DELETE FROM productos WHERE nombre = ?"
            params = (nombre_producto,)
            cursor.execute(query_sql, params)
            connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            print_message_error(f"Error al eliminar producto: {e}")
            return False

def actualizar_producto_por_id(id_producto, nuevo_nombre, nueva_cantidad, nuevo_precio, nueva_descripcion, nuevo_stock_minimo, nuevo_stock_maximo):
    """Actualiza el nombre, cantidad, precio, descripción y umbrales de stock de un producto por su ID."""
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            query_sql = "UPDATE productos SET nombre = ?, cantidad = ?, precio = ?, descripcion = ?, stock_minimo = ?, stock_maximo = ? WHERE id = ?"
            params = (nuevo_nombre, nueva_cantidad, nuevo_precio, nueva_descripcion, nuevo_stock_minimo, nuevo_stock_maximo, id_producto)
            cursor.execute(query_sql, params)
            connection.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            print_message_error(f"Error en la base de datos al actualizar: {e}")
            return False

def productos_stock_alto():
    """Obtiene todos los productos que tienen stock alto (cantidad >= stock_maximo)."""
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE cantidad >= stock_maximo"
        cursor.execute(query_sql)
        return cursor.fetchall()

def low_stock_products(limit):
    """Obtiene productos con stock menor o igual al límite."""
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE cantidad <= ?"
        params = (limit,)
        cursor.execute(query_sql, params)
        return cursor.fetchall()

# ============= Funciones de Configuración =============

def obtener_configuracion(clave):
    """Obtiene un valor de configuración por su clave."""
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT valor FROM configuracion WHERE clave = ?"
        params = (clave,)
        cursor.execute(query_sql, params)
        resultado = cursor.fetchone()
        return resultado[0] if resultado else None

def guardar_configuracion(clave, valor):
    """Guarda o actualiza un valor de configuración."""
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            query_sql = "INSERT OR REPLACE INTO configuracion (clave, valor) VALUES (?, ?)"
            params = (clave, valor)
            cursor.execute(query_sql, params)
            connection.commit()
            return True
        except sqlite3.Error as e:
            print_message_error(f"Error al guardar configuración: {e}")
            return False
