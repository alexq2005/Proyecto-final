from colorama import init, Fore, Back, Style
from database import (
    inicializar_base_de_datos,
    insertar_producto,
    seleccionar_todos_los_productos,
    seleccionar_producto_por_id,
    seleccionar_productos_por_nombre,
    eliminar_producto_por_id,
    actualizar_producto_por_id,
    low_stock_products,
    productos_stock_alto,
    guardar_configuracion,
    obtener_configuracion,
)

init(autoreset=True)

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

        if value.isdigit():
            num = int(value)
            if num > 0 or (allow_zero and num >= 0):
                return num
            else:
                print_message_error(f"El campo {name_field} debe ser mayor a 0.")
        else:
            print_message_error(f"El campo {name_field} debe ser numérico (solo números enteros).")

def validate_price(name_field, allow_cancel=False):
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

def validate_stock_thresholds():
    print("\nConfigurando umbrales de stock:")
    stock_minimo = validate_number("stock mínimo (por defecto 5, presione Enter para usar)", allow_zero=True)
    if stock_minimo is None or stock_minimo == 0:
        stock_minimo = 5

    while True:
        stock_maximo = validate_number("stock máximo (por defecto 50, presione Enter para usar)", allow_zero=True)
        if stock_maximo is None or stock_maximo == 0:
            stock_maximo = 50

        if stock_maximo > stock_minimo:
            return stock_minimo, stock_maximo
        else:
            print_message_error("El stock máximo debe ser mayor que el stock mínimo.")

#====================== FUNCIONES DE VISUALIZACION ====================
def show_list_products(productos):
    print(f"\n{'ID':^5}|{'Nombre':^20}|{'Descripción':^25}|{'Cantidad':^10}|{'Precio':^10}|{'Estado':^12}")
    print("-" * 90)

    for producto in productos:
        id_prod, nombre, cantidad, precio, descripcion, stock_min, stock_max = producto
        desc_str = descripcion if descripcion else ""
        if len(desc_str) > 23:
            desc_str = desc_str[:20] + "..."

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
    print(f"{Back.RED}{Fore.YELLOW}{Style.BRIGHT}🚨 Error: {message}")

def print_message_success(message):
    print(f"{Back.GREEN}{Style.BRIGHT}✅ Éxito:{Style.RESET_ALL}{Fore.GREEN} {message}")

def print_message_info(message):
    print(f"{Back.BLUE}{Style.BRIGHT}ℹ️  INFO:{Style.RESET_ALL}{Fore.BLUE} {message}")

def print_message_warning(message):
    print(f"{Back.YELLOW}{Fore.BLACK}{Style.BRIGHT}⚠️  Advertencia: {message}")

#====================== FUNCIONES PRINCIPALES ===================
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

def create_product():
    print_message_info("Agregando un nuevo producto...")

    while True:
        nombre = input("Ingrese nombre del producto (o '0' para cancelar): ").strip()

        if nombre == '0':
            print_message_info("Operación cancelada.")
            return

        if not nombre:
            print_message_error("El campo nombre del producto no puede estar vacío.")
            continue

        productos_similares = seleccionar_productos_por_nombre(nombre)

        if productos_similares:
            print(f"\n{Style.BRIGHT}Productos similares encontrados:{Style.RESET_ALL}")
            for idx, prod in enumerate(productos_similares, 1):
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
                    producto_seleccionado = productos_similares[opcion - 1]
                    print_message_info(f"Producto seleccionado: {producto_seleccionado[1]}")
                    update_product_by_existing_name(producto_seleccionado[0])
                    return
                elif opcion == len(productos_similares) + 1:
                    break
                else:
                    print_message_error("Opción inválida. Intente nuevamente.")
                    continue
            except ValueError:
                print_message_error("Debe ingresar un número válido.")
                continue
        else:
            break

    cantidad = validate_number("cantidad", allow_zero=True, allow_cancel=True)
    if cantidad is None:
        print_message_info("Operación cancelada.")
        return

    precio = validate_price("precio", allow_cancel=True)
    if precio is None:
        print_message_info("Operación cancelada.")
        return

    descripcion = input("\nIngrese descripción del producto (opcional, presione Enter para omitir): ").strip()
    if not descripcion:
        descripcion = None

    print("\n¿Desea configurar umbrales de stock personalizados? (s/n, '0' para cancelar): ", end="")
    config_custom = input().strip().lower()

    if config_custom == '0':
        print_message_info("Operación cancelada.")
        return
    elif config_custom == 's':
        stock_minimo, stock_maximo = validate_stock_thresholds()
    else:
        stock_minimo, stock_maximo = 5, 50
        print_message_info(f"Usando valores por defecto: Stock mínimo={stock_minimo}, Stock máximo={stock_maximo}")

    result = insertar_producto(nombre, cantidad, precio, descripcion, stock_minimo, stock_maximo)

    if result:
        print_message_success(f"Producto '{nombre}' agregado exitosamente.")
    else:
        print_message_error("El producto no pudo ser creado. Intente con otros valores.")

def list_products():
    productos = seleccionar_todos_los_productos()

    if productos:
        print(f"\n{Style.BRIGHT}Productos en el inventario ({len(productos)}):{Style.RESET_ALL}")
        show_list_products(productos)
    else:
        print_message_info("No hay productos en el inventario.")

def search_product():
    productos = seleccionar_todos_los_productos()

    if not productos:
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
        while True:
            id_producto = validate_number("ID del producto a buscar", allow_cancel=True)
            if id_producto is None:
                print_message_info("Búsqueda cancelada.")
                return

            producto = seleccionar_producto_por_id(id_producto)

            if producto:
                print_message_success("Producto encontrado:")
                show_list_products([producto])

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

            productos_encontrados = seleccionar_productos_por_nombre(nombre)

            if productos_encontrados:
                print_message_success(f"Se encontraron {len(productos_encontrados)} producto(s):")
                show_list_products(productos_encontrados)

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

def delete_product():
    productos = seleccionar_todos_los_productos()

    if not productos:
        print_message_info("No hay productos en el inventario.")
        return

    print_message_info("Eliminando un producto...")

    while True:
        show_list_products(productos)
        print("\nIngrese '0' para cancelar la operación")

        id_input = input("Ingrese ID del producto a eliminar: ").strip()

        if id_input == '0':
            print_message_info("Operación de eliminación cancelada.")
            return

        if not id_input.isdigit():
            print_message_error("Debe ingresar un número válido.")
            reintentar = input("¿Desea intentar nuevamente? (s/n): ").strip().lower()
            if reintentar != 's':
                print_message_info("Operación cancelada.")
                return
            continue

        id_producto = int(id_input)
        producto = seleccionar_producto_por_id(id_producto)

        if producto:
            confirmacion = input(f"\n¿Desea eliminar realmente el producto '{producto[1]}' (ID: {id_producto})? (s/n): ").strip().lower()

            if confirmacion == 's':
                result = eliminar_producto_por_id(id_producto)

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

def update_product_by_existing_name(id_producto):
    producto = seleccionar_producto_por_id(id_producto)
    if not producto:
        print_message_error("Producto no encontrado.")
        return

    _, nombre_actual, cantidad_actual, precio_actual, descripcion_actual, stock_min_actual, stock_max_actual = producto

    print(f"\n{Style.BRIGHT}Actualizando producto existente: {nombre_actual}{Style.RESET_ALL}")

    print(f"\nCantidad actual: {cantidad_actual}")
    cantidad_agregar = validate_number("cantidad a agregar", allow_zero=True, allow_cancel=True)
    if cantidad_agregar is None:
        print_message_info("Operación cancelada.")
        return

    nueva_cantidad = cantidad_actual + cantidad_agregar
    print_message_info(f"Nueva cantidad total: {nueva_cantidad}")

    print(f"\nPrecio actual: ${precio_actual:.2f}")
    cambiar_precio = input("¿Desea cambiar el precio? (s/n): ").strip().lower()

    if cambiar_precio == 's':
        nuevo_precio = validate_price("nuevo precio", allow_cancel=True)
        if nuevo_precio is None:
            nuevo_precio = precio_actual
            print_message_info("Se mantendrá el precio actual.")
    else:
        nuevo_precio = precio_actual

    result = actualizar_producto_por_id(id_producto, nombre_actual, nueva_cantidad, nuevo_precio, descripcion_actual, stock_min_actual, stock_max_actual)

    if result:
        print_message_success(f"Producto '{nombre_actual}' actualizado exitosamente.")
        print(f"  - Cantidad agregada: +{cantidad_agregar} (Total: {nueva_cantidad})")
        if cambiar_precio == 's':
            print(f"  - Precio actualizado: ${nuevo_precio:.2f}")
    else:
        print_message_error("No se pudo actualizar el producto.")

def update_product():
    productos = seleccionar_todos_los_productos()

    if not productos:
        print_message_info("No hay productos en el inventario.")
        return

    print_message_info("Modificando un producto...")
    show_list_products(productos)

    print("\nIngrese '0' para cancelar la operación")
    id_input = input("Ingrese ID del producto a modificar: ").strip()

    if id_input == '0':
        print_message_info("Operación de modificación cancelada.")
        return

    if not id_input.isdigit():
        print_message_error("Debe ingresar un número válido.")
        return

    id_producto = int(id_input)
    producto = seleccionar_producto_por_id(id_producto)

    if not producto:
        print_message_error(f"El producto con ID {id_producto} no existe en el inventario.")
        return

    _, nombre_actual, cantidad_actual, precio_actual, descripcion_actual, stock_min_actual, stock_max_actual = producto

    print(f"\n{Style.BRIGHT}Producto seleccionado:{Style.RESET_ALL}")
    show_list_products([producto])

    confirmacion = input("\n¿Desea modificar este producto? (s/n): ").strip().lower()
    if confirmacion != 's':
        print_message_info("Operación de modificación cancelada.")
        return

    print(f"\n{Style.BRIGHT}Editando producto: {nombre_actual}{Style.RESET_ALL}")
    print_message_info("Presione Enter para mantener el valor actual")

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

    descripcion_display = descripcion_actual if descripcion_actual else "(sin descripción)"
    nueva_descripcion_input = input(f"Nueva descripción ({descripcion_display}): ").strip()
    if not nueva_descripcion_input:
        nueva_descripcion = descripcion_actual
    else:
        nueva_descripcion = nueva_descripcion_input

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

    result = actualizar_producto_por_id(id_producto, nuevo_nombre, nueva_cantidad, nuevo_precio, nueva_descripcion, nuevo_stock_min, nuevo_stock_max)

    if result:
        print_message_success(f"Producto con ID {id_producto} actualizado exitosamente.")
    else:
        print_message_error(f"No se pudo actualizar el producto con ID {id_producto}.")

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
        limit = validate_number("límite de stock para el reporte")
        productos_filtrados = low_stock_products(limit)
        titulo = f"Productos con stock menor o igual a {limit}"

    elif opcion == '2':
        productos_filtrados = productos_stock_alto()
        titulo = "Productos con stock alto (cantidad >= stock máximo)"

    elif opcion == '3':
        productos_filtrados = seleccionar_todos_los_productos()
        titulo = "Todos los productos del inventario"

    else:
        print_message_error("Opción inválida.")
        return

    if productos_filtrados:
        if opcion in ['1', '2']:
            print(f"\nSe encontraron {len(productos_filtrados)} producto(s).")
            print("1 - Ver todos")
            print("2 - Ver cantidad específica")
            opcion_cantidad = input("Seleccione una opción (1 o 2): ").strip()

            if opcion_cantidad == '2':
                cantidad_mostrar = validate_number("cantidad de productos a mostrar")
                if cantidad_mostrar > len(productos_filtrados):
                    print_message_warning(f"Solo hay {len(productos_filtrados)} productos. Se mostrarán todos.")
                productos_a_mostrar = productos_filtrados[:cantidad_mostrar]
            else:
                productos_a_mostrar = productos_filtrados
        else:
            productos_a_mostrar = productos_filtrados

        print(f"\n{Style.BRIGHT}{titulo}:{Style.RESET_ALL}")
        show_list_products(productos_a_mostrar)

        total_items = sum(p[2] for p in productos_a_mostrar)
        valor_total = sum(p[2] * p[3] for p in productos_a_mostrar)

        print("\n" + "-" * 90)
        print(f"{Style.BRIGHT}Resumen del reporte:{Style.RESET_ALL}")
        print(f"  - Productos mostrados: {len(productos_a_mostrar)} de {len(productos_filtrados)}")
        print(f"  - Total de ítems: {total_items}")
        print(f"  - Valor total: ${valor_total:.2f}")

        if opcion == '3' and len(productos_a_mostrar) == len(productos_filtrados):
            filtrar = input("\n¿Desea ver solo una cantidad específica? (s/n): ").strip().lower()
            if filtrar == 's':
                cantidad_mostrar = validate_number("cantidad de productos a mostrar")
                if cantidad_mostrar is not None and cantidad_mostrar > 0:
                    if cantidad_mostrar > len(productos_filtrados):
                        print_message_warning(f"Solo hay {len(productos_filtrados)} productos.")

                    productos_filtrados_especificos = productos_filtrados[:cantidad_mostrar]
                    print(f"\n{Style.BRIGHT}Mostrando {cantidad_mostrar} productos:{Style.RESET_ALL}")
                    show_list_products(productos_filtrados_especificos)

                    total_items_filtrado = sum(p[2] for p in productos_filtrados_especificos)
                    valor_total_filtrado = sum(p[2] * p[3] for p in productos_filtrados_especificos)

                    print("\n" + "-" * 90)
                    print(f"{Style.BRIGHT}Resumen (filtrado):{Style.RESET_ALL}")
                    print(f"  - Productos mostrados: {len(productos_filtrados_especificos)}")
                    print(f"  - Total de ítems: {total_items_filtrado}")
                    print(f"  - Valor total: ${valor_total_filtrado:.2f}")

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

def main():
    inicializar_base_de_datos()

    nombre_tienda = obtener_configuracion('nombre_sistema')

    if not nombre_tienda:
        nombre_tienda = input("Ingrese el nombre de su tienda o sistema: ").strip()
        if not nombre_tienda:
            nombre_tienda = "Sistema de Gestión de Productos"
        guardar_configuracion('nombre_sistema', nombre_tienda)

    mensaje_bienvenida = f"Bienvenido a '{nombre_tienda}'"
    print("\n" + Fore.MAGENTA + Style.BRIGHT + "*" * (len(mensaje_bienvenida) + 4))
    print(f"* {mensaje_bienvenida} *")
    print("*" * (len(mensaje_bienvenida) + 4) + Style.RESET_ALL)

    while True:
        option = show_menu()

        if option == '1':
            create_product()
        elif option == '2':
            list_products()
        elif option == '3':
            search_product()
        elif option == '4':
            delete_product()
        elif option == '5':
            update_product()
        elif option == '6':
            low_stock_report()
        elif option == '7':
            cambiar_nombre_sistema()
        elif option == '8':
            print(f"\n{Fore.GREEN}✅ Gracias por usar el sistema de gestión. ¡Hasta pronto!")
            break
        else:
            print_message_error("Opción incorrecta. Intente nuevamente.")

    print(f"\n{Fore.CYAN}Gracias por usar el sistema de gestión de productos.")

if __name__ == "__main__":
    main()
