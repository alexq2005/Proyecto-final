import sqlite3
from colorama import init, Fore, Back, Style
init(autoreset=True)

#======================= VARIABLES GLOBALES ======================
DB_NAME = "Inventario.db"

#====================== FUNCIONES DE BASE DE DATOS ==============


#Funcion que ejecuta consultas SQL con parámetros que necesitan commit.
#Sirve para CREATE, UPDATE, DELETE.



def execute_query(query_sql, params=()):

    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            cursor.execute(query_sql, params)
            connection.commit()
            return True
        except sqlite3.Error as e:
            connection.rollback()
            print_message_error(f"Error al ejecutar consulta: {e}")
            return False

def inicializar_base_de_datos():
    """
    Crea la estructura de la base de datos si no existe.
    Crea la tabla de productos y la tabla de configuración.
    """
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            # Crear tabla de productos
            query_productos = """
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    cantidad INTEGER NOT NULL,
                    precio REAL NOT NULL,
                    descripcion TEXT,
                    stock_minimo INTEGER DEFAULT 5,
                    stock_maximo INTEGER DEFAULT 50
                )
            """
            cursor.execute(query_productos)

            # Crear tabla de configuración
            query_config = """
                CREATE TABLE IF NOT EXISTS configuracion (
                    clave TEXT PRIMARY KEY,
                    valor TEXT NOT NULL
                )
            """
            cursor.execute(query_config)
            
            # Migración: Agregar columnas si no existen
            cursor.execute("PRAGMA table_info(productos)")
            columnas_existentes = [columna[1] for columna in cursor.fetchall()]
            
            if 'stock_minimo' not in columnas_existentes:
                cursor.execute("ALTER TABLE productos ADD COLUMN stock_minimo INTEGER DEFAULT 5")
                print_message_info("Migración: Columna 'stock_minimo' agregada.")
            
            if 'stock_maximo' not in columnas_existentes:
                cursor.execute("ALTER TABLE productos ADD COLUMN stock_maximo INTEGER DEFAULT 50")
                print_message_info("Migración: Columna 'stock_maximo' agregada.")
            
            if 'descripcion' not in columnas_existentes:
                cursor.execute("ALTER TABLE productos ADD COLUMN descripcion TEXT")
                print_message_info("Migración: Columna 'descripcion' agregada.")
            
            connection.commit()
        except sqlite3.Error as e:
            print_message_error(f"Error al inicializar la base de datos: {e}")

def guardar_configuracion(clave, valor):
    """Guarda o actualiza un valor en la tabla de configuración."""
    query_sql = "INSERT OR REPLACE INTO configuracion (clave, valor) VALUES (?, ?)"
    params = (clave, valor)
    return execute_query(query_sql, params)

def obtener_configuracion(clave):
    """Obtiene un valor de la tabla de configuración."""
    with sqlite3.connect(DB_NAME) as connection:
        try:
            cursor = connection.cursor()
            query_sql = "SELECT valor FROM configuracion WHERE clave = ?"
            params = (clave,)
            cursor.execute(query_sql, params)
            resultado = cursor.fetchone()
            if resultado:
                return resultado[0]
            return None
        except sqlite3.Error as e:
            print_message_error(f"Error al obtener configuración: {e}")
            return None


def insert_product(nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo):
    """
    Inserta un nuevo producto en la base de datos.
    """
    query_sql = """
        INSERT INTO productos (nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    params = (nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo)
    return execute_query(query_sql, params)

def select_all_products():
    """
    Obtiene todos los productos de la base de datos.
    """
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM productos")
        return cursor.fetchall()

def select_product_by_id(id_producto):
    """
    Obtiene un producto por su ID.
    """
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE id = ?"
        params = (id_producto,)
        cursor.execute(query_sql, params)
        return cursor.fetchone()

def select_products_by_name(nombre):
    """
    Busca productos por nombre (búsqueda parcial).
    """
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE nombre LIKE ?"
        params = (f'%{nombre}%',)
        cursor.execute(query_sql, params)
        return cursor.fetchall()

def delete_product_by_id(id_producto):
    """
    Elimina un producto por su ID.
    """
    query_sql = "DELETE FROM productos WHERE id = ?"
    params = (id_producto,)
    return execute_query(query_sql, params)

def update_product_by_id(id_producto, nuevo_nombre, nueva_cantidad, nuevo_precio, nueva_descripcion, nuevo_stock_min, nuevo_stock_max):
    """
    Actualiza un producto por su ID.
    """
    query_sql = """
        UPDATE productos
        SET nombre = ?, cantidad = ?, precio = ?, descripcion = ?, stock_minimo = ?, stock_maximo = ?
        WHERE id = ?
    """
    params = (nuevo_nombre, nueva_cantidad, nuevo_precio, nueva_descripcion, nuevo_stock_min, nuevo_stock_max, id_producto)
    return execute_query(query_sql, params)

#Obtiene productos con stock menor o igual al límite.   

def low_stock_products(limit):

    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE cantidad <= ?"
        params = (limit,)
        cursor.execute(query_sql, params)
        return cursor.fetchall()

#Obtiene productos con stock alto (cantidad >= stock máximo).
def productos_stock_alto():
    """
    Obtiene productos cuyo stock es igual o superior al máximo definido.
    """
    with sqlite3.connect(DB_NAME) as connection:
        cursor = connection.cursor()
        query_sql = "SELECT * FROM productos WHERE cantidad >= stock_maximo"
        cursor.execute(query_sql)
        return cursor.fetchall()


#Valida que una cadena no esté vacía y solo contenga letras y espacios.
#Permite cancelar con '0' si allow_cancel=True.

#====================== FUNCIONES VALIDACION ====================
def validate_string(name_field, allow_cancel=False):
  
    while True:
        if allow_cancel:
            value = input(f"Ingrese {name_field} (o '0' para cancelar): ").strip()
            if value == '0':
                return None
        else:
            value = input(f"Ingrese {name_field}: ").strip()
        
        if not value:
            print_message_error(f"El campo {name_field} no puede estar vacío.")
        elif value.replace(" ", "").isalpha():
            return value
        else:
            print_message_error(f"El campo {name_field} solo puede contener letras y espacios (mayúsculas y minúsculas).")

#Valida y solicita el número de un producto.
#Valida que el número sea un número entero positivo.
#Solo acepta caracteres numéricos.
#Permite cancelar con '0' si allow_cancel=True.

def validate_number(name_field, allow_zero=False, allow_cancel=False):
    while True:
        if allow_cancel:
            value = input(f"Ingrese {name_field} (o '0' para cancelar): ").strip()
            if value == '0' and not allow_zero:
                return None
        else:
            value = input(f"Ingrese {name_field}: ").strip()
        
        if not value:
            print_message_error(f"El campo {name_field} no puede estar vacío.")
            continue
        
        # Validar que solo contenga dígitos
        if value.isdigit():
            num = int(value)
            if num > 0 or (allow_zero and num >= 0):
                return num
            else:
                print_message_error(f"El campo {name_field} debe ser mayor a 0.")
        else:
            print_message_error(f"El campo {name_field} debe ser numérico (solo números enteros).")

#Valida que el precio sea un número decimal positivo.
#Solo acepta caracteres numéricos y punto decimal.
#Permite cancelar con '0' si allow_cancel=True.

def validate_price(name_field, allow_cancel=False):
    """
    Valida que el precio sea un número decimal positivo.
    Solo acepta caracteres numéricos y punto decimal.
    Permite cancelar con '0' si allow_cancel=True.
    """
    while True:
        if allow_cancel:
            value_str = input(f"Ingrese {name_field} (o '0' para cancelar): ").strip()
            if value_str == '0':
                return None
        else:
            value_str = input(f"Ingrese {name_field}: ").strip()
        
        if not value_str:
            print_message_error(f"El campo {name_field} no puede estar vacío.")
            continue
        
        # Validar que solo contenga dígitos y punto decimal
        if all(c.isdigit() or c == '.' for c in value_str) and value_str.count('.') <= 1:
            try:
                value = float(value_str)
                if value > 0:
                    return value
                else:
                    print_message_error(f"El {name_field} debe ser mayor a 0.")
            except ValueError:
                print_message_error(f"El {name_field} debe ser un número válido.")
        else:
            print_message_error(f"El {name_field} solo puede contener números y punto decimal.")

#Valida y solicita los umbrales de stock mínimo y máximo.

def validate_stock_thresholds():
    print("\nConfigurando umbrales de stock:")
    stock_minimo = validate_number("stock mínimo (por defecto 5, presione Enter para usar)", allow_zero=True)
    if stock_minimo == 0:
        stock_minimo = 5
    
    while True:
        stock_maximo = validate_number("stock máximo (por defecto 50, presione Enter para usar)", allow_zero=True)
        if stock_maximo == 0:
            stock_maximo = 40
        
        if stock_maximo > stock_minimo:
            return stock_minimo, stock_maximo
        else:
            print_message_error("El stock máximo debe ser mayor que el stock mínimo.")


#Muestra la lista de productos en formato tabular con indicadores de estado.
def show_list_products(productos):

    print(f"\n{'ID':^5}|{'Nombre':^20}|{'Descripción':^25}|{'Cantidad':^10}|{'Precio':^10}|{'Estado':^12}")
    print("-" * 90)
    
    for producto in productos:
        id_prod, nombre, cantidad, precio, descripcion, stock_min, stock_max = producto
        desc_str = descripcion if descripcion else ""
        if len(desc_str) > 23:
            desc_str = desc_str[:20] + "..."
        
        # Determinar estado del stock
        if cantidad == 0:
            estado = f"{Fore.RED}AGOTADO{Style.RESET_ALL}"
        elif cantidad <= stock_min:
            estado = f"{Fore.YELLOW}STOCK BAJO{Style.RESET_ALL}"
        elif cantidad >= stock_max:
            estado = f"{Fore.CYAN}STOCK ALTO{Style.RESET_ALL}"
        else:
            estado = f"{Fore.GREEN}OK{Style.RESET_ALL}"
        
        print(f"{id_prod:^5}|{nombre:^20}|{desc_str:^25}|{cantidad:^10}|${precio:^9.2f}|{estado:^12}")

def print_message_error(message):
    """Imprime un mensaje de error."""
    print(f"{Back.RED}{Fore.YELLOW}{Style.BRIGHT}🚨 Error: {message}")

def print_message_success(message):
    """Imprime un mensaje de éxito."""
    print(f"{Back.GREEN}{Style.BRIGHT}✅ Éxito:{Style.RESET_ALL}{Fore.GREEN} {message}")

def print_message_info(message):
    """Imprime un mensaje informativo."""
    print(f"{Back.BLUE}{Style.BRIGHT}ℹ️  INFO:{Style.RESET_ALL}{Fore.BLUE} {message}")

def print_message_warning(message):
    """Imprime un mensaje de advertencia."""
    print(f"{Back.YELLOW}{Fore.BLACK}{Style.BRIGHT}⚠️  Advertencia: {message}")

#====================== FUNCIONES PRINCIPALES ===================

#Muestra el menú de opciones y permite el ingreso de una opción.

def show_menu():
    menu = """
    ******** Menú de Opciones ********
    1. Agregar producto
    2. Mostrar productos
    3. Buscar producto
    4. Eliminar producto
    5. Modificar/Actualizar producto
    6. Reporte de stock
    7. Cambiar nombre del sistema
    8. Salir
    **********************************
    """
    print(f"{Fore.CYAN}{Style.BRIGHT}{menu}")
    option = input(f"{Fore.YELLOW}Seleccione una opción (1-8): {Style.RESET_ALL}")
    return option

#Crea un nuevo producto con sistema predictivo para productos existentes.

def create_product():

    print_message_info("Agregando un nuevo producto...")
    
    # Sistema predictivo de nombres
    while True:
        nombre = input("Ingrese nombre del producto (o '0' para cancelar): ").strip()
        
        if nombre == '0':
            print_message_info("Operación cancelada.")
            return
        
        if not nombre:
            print_message_error("El campo nombre del producto no puede estar vacío.")
            continue
        
        # Buscar productos similares (método predictivo)
        productos_similares = select_products_by_name(nombre)
        
        if productos_similares:
            print(f"\n{Style.BRIGHT}Productos similares encontrados:{Style.RESET_ALL}")
            for idx, prod in enumerate(productos_similares, 1):
                # Calcular estado del stock
                # Tuple structure: (id, nombre, cantidad, precio, descripcion, stock_min, stock_max)
                cantidad, stock_min, stock_max = prod[2], prod[5], prod[6]
                if cantidad == 0:
                    estado = "AGOTADO"
                elif cantidad <= stock_min:
                    estado = "STOCK BAJO"
                elif cantidad >= stock_max:
                    estado = "STOCK ALTO"
                else:
                    estado = "OK"
                print(f"  {idx}. {prod[1]} - Cantidad: {cantidad} - Precio: ${prod[3]:.2f} - Desc: {prod[4] if prod[4] else 'N/A'} - {estado}")
            
            print(f"\nOpciones:")
            print(f"  0 - Cancelar")
            for idx in range(1, len(productos_similares) + 1):
                print(f"  {idx} - Seleccionar producto {idx}")
            print(f"  {len(productos_similares) + 1} - Continuar con '{nombre}' como nuevo producto")
            
            seleccion = input(f"\nSeleccione una opción (0-{len(productos_similares) + 1}): ").strip()
            
            if seleccion == '0':
                print_message_info("Operación cancelada.")
                return
            
            try:
                opcion = int(seleccion)
                if 1 <= opcion <= len(productos_similares):
                    # Producto seleccionado de la lista
                    producto_seleccionado = productos_similares[opcion - 1]
                    print_message_info(f"Producto seleccionado: {producto_seleccionado[1]}")
                    update_product_by_existing_name(producto_seleccionado[0])
                    return
                elif opcion == len(productos_similares) + 1:
                    # Continuar con el nombre ingresado como nuevo producto
                    break
                else:
                    print_message_error("Opción inválida. Intente nuevamente.")
                    continue
            except ValueError:
                print_message_error("Debe ingresar un número válido.")
                continue
        else:
            # No hay productos similares, solo validar que no esté vacío
            break
    
    cantidad = validate_number("cantidad", allow_zero=True, allow_cancel=True)
    if cantidad is None:
        print_message_info("Operación cancelada.")
        return
    
    precio = validate_price("precio", allow_cancel=True)
    if precio is None:
        print_message_info("Operación cancelada.")
        return
    
    # Solicitar descripción (opcional)
    descripcion = input("\nIngrese descripción del producto (opcional, presione Enter para omitir): ").strip()
    if not descripcion:
        descripcion = None
    
    # Solicitar umbrales de stock con valores por defecto
    print("\n¿Desea configurar umbrales de stock personalizados? s/n  '0' para cancelar: ", end="")
    config_custom = input().strip().lower()
    
    if config_custom == '0':
        print_message_info("Operación cancelada.")
        return
    elif config_custom == 's':
        stock_minimo, stock_maximo = validate_stock_thresholds()
    else:
        stock_minimo, stock_maximo = 5, 50
        print_message_info(f"Usando valores por defecto: Stock mínimo={stock_minimo}, Stock máximo={stock_maximo}")
    
    result = insert_product(nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo)
    
    if result:
        print_message_success(f"Producto '{nombre}' agregado exitosamente.")
    else:
        print_message_error("El producto no pudo ser creado. Intente con otros valores.")


#Lista todos los productos de la base de datos.

def list_products():
    productos = select_all_products()
    
    if len(productos) > 0:
        print(f"\n{Style.BRIGHT}Productos en el inventario ({len(productos)}):{Style.RESET_ALL}")
        show_list_products(productos)
    else:
        print_message_info("No hay productos en el inventario.")

#Busca un producto por ID o por nombre.
def search_product():


    productos = select_all_products()
    
    if len(productos) == 0:
        print_message_info("No hay productos en el inventario.")
        return
    
    print_message_info("Buscando producto...")
    print("1 - Buscar por ID")
    print("2 - Buscar por Nombre")
    opcion = input("Seleccione una opción (1 o 2, o '0' para cancelar): ").strip()
    
    if opcion == '0':
        print_message_info("Búsqueda cancelada.")
        return
    
    elif opcion == '1':
        # Buscar por ID con opción de reintentar y confirmación
        while True:
            id_producto = validate_number("ID del producto a buscar", allow_cancel=True)
            if id_producto is None:
                print_message_info("Búsqueda cancelada.")
                return
            
            producto = select_product_by_id(id_producto)
            
            if producto:
                print_message_success("Producto encontrado:")
                show_list_products([producto])
                
                # Preguntar si es el producto correcto
                confirmacion = input("\n¿Es este el producto que buscaba? (s/n/0 para cancelar): ").strip().lower()
                if confirmacion == 's':
                    print_message_success("Búsqueda completada.")
                    return
                elif confirmacion == '0':
                    print_message_info("Búsqueda cancelada.")
                    return
                else:
                    reintentar = input("¿Desea buscar otro producto? (s/n): ").strip().lower()
                    if reintentar != 's':
                        print_message_info("Búsqueda cancelada.")
                        return
            else:
                print_message_error(f"No se encontró ningún producto con el ID {id_producto}.")
                reintentar = input("¿Desea intentar con otro ID? (s/n/0 para cancelar): ").strip().lower()
                if reintentar != 's':
                    print_message_info("Búsqueda cancelada.")
                    return
    
    elif opcion == '2':
        # Buscar por nombre con opción de reintentar
        while True:
            nombre = input("Ingrese el nombre del producto a buscar (o '0' para cancelar): ").strip()
            
            if nombre == '0':
                print_message_info("Búsqueda cancelada.")
                return
            
            if not nombre:
                print_message_error("El nombre no puede estar vacío.")
                reintentar = input("¿Desea intentar nuevamente? (s/n/0 para cancelar): ").strip().lower()
                if reintentar != 's':
                    print_message_info("Búsqueda cancelada.")
                    return
                continue
            
            productos_encontrados = select_products_by_name(nombre)
            
            if productos_encontrados:
                print_message_success(f"Se encontraron {len(productos_encontrados)} producto(s):")
                show_list_products(productos_encontrados)
                
                # Opción adicional después de mostrar resultados
                continuar = input("\n¿Desea buscar otro producto? (s/n): ").strip().lower()
                if continuar != 's':
                    print_message_info("Búsqueda finalizada.")
                    return
            else:
                print_message_error(f"No se encontraron productos con el nombre '{nombre}'.")
                reintentar = input("¿Desea intentar con otro nombre? (s/n/0 para cancelar): ").strip().lower()
                if reintentar != 's':
                    print_message_info("Búsqueda cancelada.")
                    return
    
    else:
        print_message_error("Opción inválida. Seleccione 1, 2 o '0' para cancelar.")

#Elimina un producto por su ID con confirmación y opción de cancelar.
def delete_product():
    productos = select_all_products()
    
    if len(productos) == 0:
        print_message_info("No hay productos en el inventario.")
        return
    
    print_message_info("Eliminando un producto...")
    
    while True:
        show_list_products(productos)
        print("\nIngrese '0' para cancelar la operación")
        
        id_input = input("Ingrese ID del producto a eliminar: ").strip()
        
        # Opción de cancelar
        if id_input == '0':
            print_message_info("Operación de eliminación cancelada.")
            return
        
        # Validar que sea un número
        if not id_input.isdigit():
            print_message_error("Debe ingresar un número válido.")
            reintentar = input("¿Desea intentar nuevamente? (s/n): ").strip().lower()
            if reintentar != 's':
                print_message_info("Operación cancelada.")
                return
            continue
        
        id_producto = int(id_input)
        
        # Verificar que existe el producto
        producto = select_product_by_id(id_producto)
        
        if producto:
            confirmacion = input(f"\n¿Desea eliminar realmente el producto '{producto[1]}' (ID: {id_producto})? (s/n): ").strip().lower()
            
            if confirmacion == 's':
                result = delete_product_by_id(id_producto)
                
                if result:
                    print_message_success(f"Producto '{producto[1]}' eliminado exitosamente.")
                    return
                else:
                    print_message_error("El producto no se pudo eliminar.")
                    return
            elif confirmacion == 'n':
                print_message_info("Eliminación cancelada.")
                continuar = input("¿Desea eliminar otro producto? (s/n): ").strip().lower()
                if continuar != 's':
                    return
            else:
                print_message_warning("Respuesta no válida. Operación cancelada.")
                return
        else:
            print_message_error(f"El producto con ID {id_producto} no existe en el inventario.")
            reintentar = input("¿Desea intentar con otro ID? (s/n): ").strip().lower()
            if reintentar != 's':
                print_message_info("Operación cancelada.")
                return


# Actualiza un producto existente sumando cantidad y opcionalmente cambiando precio.

def update_product_by_existing_name(id_producto):
 
    producto = select_product_by_id(id_producto)
    if not producto:
        print_message_error("Producto no encontrado.")
        return
    
    _, nombre_actual, cantidad_actual, precio_actual, descripcion_actual, stock_min_actual, stock_max_actual = producto
    
    print(f"\n{Style.BRIGHT}Actualizando producto existente: {nombre_actual}{Style.RESET_ALL}")
    
    # Solicitar cantidad a agregar
    print(f"\nCantidad actual: {cantidad_actual}")
    cantidad_agregar = validate_number("cantidad a agregar", allow_zero=True, allow_cancel=True)
    if cantidad_agregar is None:
        print_message_info("Operación cancelada.")
        return
    
    nueva_cantidad = cantidad_actual + cantidad_agregar
    print_message_info(f"Nueva cantidad total: {nueva_cantidad}")
    
    # Preguntar si desea cambiar el precio
    print(f"\nPrecio actual: ${precio_actual:.2f}")
    cambiar_precio = input("¿Desea cambiar el precio? (s/n): ").strip().lower()
    
    if cambiar_precio == 's':
        nuevo_precio = validate_price("nuevo precio", allow_cancel=True)
        if nuevo_precio is None:
            nuevo_precio = precio_actual
            print_message_info("Se mantendrá el precio actual.")
    else:
        nuevo_precio = precio_actual
    
    # Actualizar el producto
    result = update_product_by_id(id_producto, nombre_actual, nueva_cantidad, nuevo_precio, descripcion_actual, stock_min_actual, stock_max_actual)
    
    if result:
        print_message_success(f"Producto '{nombre_actual}' actualizado exitosamente.")
        print(f"  - Cantidad agregada: +{cantidad_agregar} (Total: {nueva_cantidad})")
        if cambiar_precio == 's':
            print(f"  - Precio actualizado: ${nuevo_precio:.2f}")
    else:
        print_message_error("No se pudo actualizar el producto.")


#Actualiza un producto existente por su ID con opción de cancelar.

def update_product():
    productos = select_all_products()
    
    if len(productos) == 0:
        print_message_info("No hay productos en el inventario.")
        return
    
    print_message_info("Modificando un producto...")
    show_list_products(productos)
    
    print("\nIngrese '0' para cancelar la operación")
    id_input = input("Ingrese ID del producto a modificar: ").strip()
    
    # Opción de cancelar
    if id_input == '0':
        print_message_info("Operación de modificación cancelada.")
        return
    
    # Validar que sea un número
    if not id_input.isdigit():
        print_message_error("Debe ingresar un número válido.")
        return
    
    id_producto = int(id_input)
    
    # Verificar que existe el producto
    producto = select_product_by_id(id_producto)
    
    if not producto:
        print_message_error(f"El producto con ID {id_producto} no existe en el inventario.")
        return
    
    _, nombre_actual, cantidad_actual, precio_actual, descripcion_actual, stock_min_actual, stock_max_actual = producto
    
    print(f"\n{Style.BRIGHT}Producto seleccionado:{Style.RESET_ALL}")
    show_list_products([producto])
    
    # Confirmar si desea modificar este producto
    confirmacion = input("\n¿Desea modificar este producto? (s/n): ").strip().lower()
    if confirmacion != 's':
        print_message_info("Operación de modificación cancelada.")
        return
    
    print(f"\n{Style.BRIGHT}Editando producto: {nombre_actual}{Style.RESET_ALL}")
    print_message_info("Presione Enter para mantener el valor actual")
    
    # --- Nuevo Nombre ---

    while True:
        nuevo_nombre_input = input(f"Nuevo nombre ({nombre_actual}): ").strip()
        if not nuevo_nombre_input:
            nuevo_nombre = nombre_actual
            break
        elif nuevo_nombre_input.replace(" ", "").isalpha():
            nuevo_nombre = nuevo_nombre_input
            break
        else:
            print_message_error("El nombre solo puede contener letras y espacios.")
    
    # --- Nueva Cantidad ---
    while True:
        nueva_cantidad_input = input(f"Nueva cantidad ({cantidad_actual}): ").strip()
        if not nueva_cantidad_input:
            nueva_cantidad = cantidad_actual
            break
        elif nueva_cantidad_input.isdigit():
            nueva_cantidad = int(nueva_cantidad_input)
            if nueva_cantidad >= 0:
                break
            else:
                print_message_error("La cantidad no puede ser negativa.")
        else:
            print_message_error("Debe ingresar un número válido.")
    
    # --- Nuevo Precio ---

    while True:
        nuevo_precio_input = input(f"Nuevo precio (${precio_actual:.2f}): ").strip()
        if not nuevo_precio_input:
            nuevo_precio = precio_actual
            break
        else:
            try:
                nuevo_precio = float(nuevo_precio_input)
                if nuevo_precio > 0:
                    break
                else:
                    print_message_error("El precio debe ser mayor a 0.")
            except ValueError:
                print_message_error("Debe ingresar un número válido.")
    
    # --- Nueva Descripción ---

    descripcion_display = descripcion_actual if descripcion_actual else "(sin descripción)"
    nueva_descripcion_input = input(f"Nueva descripción ({descripcion_display}): ").strip()
    if not nueva_descripcion_input:
        nueva_descripcion = descripcion_actual
    else:
        nueva_descripcion = nueva_descripcion_input
    
    # --- Nuevo Stock Mínimo ---

    while True:
        nuevo_stock_min_input = input(f"Nuevo stock mínimo ({stock_min_actual}): ").strip()
        if not nuevo_stock_min_input:
            nuevo_stock_min = stock_min_actual
            break
        elif nuevo_stock_min_input.isdigit():
            nuevo_stock_min = int(nuevo_stock_min_input)
            if nuevo_stock_min >= 0:
                break
            else:
                print_message_error("El stock mínimo no puede ser negativo.")
        else:
            print_message_error("Debe ingresar un número válido.")
    
    # --- Nuevo Stock Máximo ---

    while True:
        nuevo_stock_max_input = input(f"Nuevo stock máximo ({stock_max_actual}): ").strip()
        if not nuevo_stock_max_input:
            nuevo_stock_max = stock_max_actual
            break
        elif nuevo_stock_max_input.isdigit():
            nuevo_stock_max = int(nuevo_stock_max_input)
            if nuevo_stock_max >= nuevo_stock_min:
                break
            else:
                print_message_error("El stock máximo debe ser mayor o igual al stock mínimo.")
        else:
            print_message_error("Debe ingresar un número válido.")
    
    result = update_product_by_id(id_producto, nuevo_nombre, nueva_cantidad, nuevo_precio, nueva_descripcion, nuevo_stock_min, nuevo_stock_max)
    
    if result:
        print_message_success(f"Producto con ID {id_producto} actualizado exitosamente.")
    else:
        print_message_error(f"No se pudo actualizar el producto con ID {id_producto}.")


#Genera reportes de stock: bajo, alto o todos los productos.

def low_stock_report():
   
    print_message_info("Generando reporte de stock...")
    print("1 - Productos con stock bajo (definir límite)")
    print("2 - Productos con stock alto")
    print("3 - Ver todos los productos")
    opcion = input("Seleccione una opción (1, 2, 3 o '0' para cancelar): ").strip()
    
    if opcion == '0':
        print_message_info("Reporte cancelado.")
        return
    
    elif opcion == '1':
        # Reporte de stock bajo
        limit = validate_number("límite de stock para el reporte")
        productos_filtrados = low_stock_products(limit)
        titulo = f"Productos con stock menor o igual a {limit}"
        
    elif opcion == '2':
        # Reporte de stock alto
        productos_filtrados = productos_stock_alto()
        titulo = "Productos con stock alto (cantidad >= stock máximo)"
        
    elif opcion == '3':
        # Ver todos los productos
        productos_filtrados = select_all_products()
        titulo = "Todos los productos del inventario"
        
    else:
        print_message_error("Opción inválida.")
        return
    
    if len(productos_filtrados) > 0:
        
        # Para opciones 1 y 2, preguntar cuántos mostrar ANTES
        if opcion in ['1', '2']:
            print(f"\nSe encontraron {len(productos_filtrados)} producto(s).")
            print("1 - Ver todos")
            print("2 - Ver cantidad específica")
            opcion_cantidad = input("Seleccione una opción (1 o 2): ").strip()
            
            if opcion_cantidad == '2':
                cantidad_mostrar = validate_number("cantidad de productos a mostrar")
                if cantidad_mostrar > len(productos_filtrados):
                    print_message_warning(f"Solo hay {len(productos_filtrados)} productos. Se mostrarán todos.")
                    cantidad_mostrar = len(productos_filtrados)
                productos_a_mostrar = productos_filtrados[:cantidad_mostrar]
            else:
                productos_a_mostrar = productos_filtrados
        
        # Para opción 3, mostrar todos PRIMERO
        else:
            productos_a_mostrar = productos_filtrados
        
        print(f"\n{Style.BRIGHT}{titulo}:{Style.RESET_ALL}")
        show_list_products(productos_a_mostrar)
       
        # Calcular estadísticas de los productos mostrados
        total_items = sum(p[2] for p in productos_a_mostrar)
        valor_total = sum(p[2] * p[3] for p in productos_a_mostrar)
        
        print("\n" + "-" * 90)
        print(f"{Style.BRIGHT}Resumen del reporte:{Style.RESET_ALL}")
        print(f"  - Productos mostrados: {len(productos_a_mostrar)} de {len(productos_filtrados)}")
        print(f"  - Total de ítems: {total_items}")
        print(f"  - Valor total: ${valor_total:.2f}")
        
        # Si mostró todos y era opción 3, preguntar si quiere filtrar
        if opcion == '3' and len(productos_a_mostrar) == len(productos_filtrados):
            filtrar = input("\n¿Desea ver solo una cantidad específica? (s/n): ").strip().lower()
            if filtrar == 's':
                cantidad_mostrar = validate_number("cantidad de productos a mostrar")
                if cantidad_mostrar > len(productos_filtrados):
                    print_message_warning(f"Solo hay {len(productos_filtrados)} productos.")
                    return
                elif cantidad_mostrar > 0:
                    productos_filtrados_especificos = productos_filtrados[:cantidad_mostrar]
                    print(f"\n{Style.BRIGHT}Mostrando {cantidad_mostrar} productos:{Style.RESET_ALL}")
                    show_list_products(productos_filtrados_especificos)
                    
                    # Recalcular estadísticas
                    total_items_filtrado = sum(p[2] for p in productos_filtrados_especificos)
                    valor_total_filtrado = sum(p[2] * p[3] for p in productos_filtrados_especificos)
                    
                    print("\n" + "-" * 90)
                    print(f"{Style.BRIGHT}Resumen (filtrado):{Style.RESET_ALL}")
                    print(f"  - Productos mostrados: {len(productos_filtrados_especificos)}")
                    print(f"  - Total de ítems: {total_items_filtrado}")
                    print(f"  - Valor total: ${valor_total_filtrado:.2f}")
        
        # Estadísticas adicionales si no se muestran todos
        if len(productos_a_mostrar) < len(productos_filtrados):
            total_items_completo = sum(p[2] for p in productos_filtrados)
            valor_total_completo = sum(p[2] * p[3] for p in productos_filtrados)
            print(f"\n{Style.BRIGHT}Total completo ({len(productos_filtrados)} productos):{Style.RESET_ALL}")
            print(f"  - Total de ítems: {total_items_completo}")
            print(f"  - Valor total: ${valor_total_completo:.2f}")
    else:
        if opcion == '1':
            print_message_info(f"No hay productos con stock menor o igual a {limit}.")
        elif opcion == '2':
            print_message_info("No hay productos con stock alto.")
        else:
            print_message_info("No hay productos en el inventario.")



#Cambia el nombre del sistema.

def cambiar_nombre_sistema():

    nombre_actual = obtener_configuracion('nombre_sistema')
    if nombre_actual:
        print(f"\n{Style.BRIGHT}Nombre actual del sistema:{Style.RESET_ALL} {nombre_actual}")
    
    nuevo_nombre = input("\nIngrese el nuevo nombre del sistema: ").strip()
    if not nuevo_nombre:
        print_message_warning("Operación cancelada. El nombre no puede estar vacío.")
        return
    
    if guardar_configuracion('nombre_sistema', nuevo_nombre):
        print_message_success(f"Nombre del sistema actualizado a '{nuevo_nombre}'")
    else:
        print_message_error("No se pudo actualizar el nombre del sistema.")



#Función principal que ejecuta el sistema de gestión.

def main():
    
    inicializar_base_de_datos()
    
    # Cargar o solicitar nombre del sistema
    nombre_tienda = obtener_configuracion('nombre_sistema')
    
    if not nombre_tienda:
        # Primera vez, solicitar nombre
        nombre_tienda = input("Ingrese el nombre de su tienda o sistema: ").strip()
        if not nombre_tienda:
            nombre_tienda = "Sistema de Gestión de Productos"
        # Guardar en la base de datos
        guardar_configuracion('nombre_sistema', nombre_tienda)
    
    mensaje_bienvenida = f"Bienvenido a '{nombre_tienda}'"
    print("\n" + Fore.MAGENTA + Style.BRIGHT + "*" * (len(mensaje_bienvenida) + 4))
    print(f"* {mensaje_bienvenida} *")
    print("*" * (len(mensaje_bienvenida) + 4) + Style.RESET_ALL)
    
    while True:
        option = show_menu()
        
        match option:
            case '1':
                create_product()
            case '2':
                list_products()
            case '3':
                search_product()
            case '4':
                delete_product()
            case '5':
                update_product()
            case '6':
                low_stock_report()
            case '7':
                cambiar_nombre_sistema()
            case '8':
                print(f"\n{Fore.GREEN}✅ Gracias por usar el sistema de gestión. ¡Hasta pronto!")
                break
            case _:
                print_message_error("Opción incorrecta. Intente nuevamente.")
    
    print(f"\n{Fore.CYAN}Gracias por usar el sistema de gestión de productos.")

#=================== ALGORITMO PRINCIPAL ==============
if __name__ == "__main__":
    main()
