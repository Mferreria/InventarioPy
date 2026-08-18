import sqlite3  
import os       
from colorama import init, Fore, Back, Style


init(autoreset=True)


DB_NAME = 'inventario.db'

def get_db_connection():
    """Establece y devuelve una conexión a la base de datos SQLite."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def crear_tabla():
    """Crea la tabla 'productos' si no existe."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT
        )
    ''')
    conn.commit()
    conn.close()

def registrar_producto():
    """Solicita los datos al usuario y guarda un nuevo producto en la BD."""
    print(Fore.CYAN + "\n--- REGISTRAR NUEVO PRODUCTO ---")
    try:
        nombre = input("Nombre: ").strip()
        if not nombre:
            print(Fore.RED + "Error: El nombre no puede estar vacío.")
            return

        descripcion = input("Descripción: ").strip()
        cantidad = int(input("Cantidad disponible: "))
        precio = float(input("Precio: "))
        categoria = input("Categoría: ").strip()

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
            VALUES (?, ?, ?, ?, ?)
        ''', (nombre, descripcion, cantidad, precio, categoria))
        conn.commit()
        conn.close()
        print(Fore.GREEN + "¡Producto registrado con éxito!")
    except ValueError:
        print(Fore.RED + "Error: Debes ingresar un número válido para cantidad y precio.")
    except sqlite3.Error as e:
        print(Fore.RED + f"Error en la base de datos: {e}")

def visualizar_productos():
    """Muestra todos los productos registrados en forma de tabla."""
    print(Fore.CYAN + "\n--- LISTA DE PRODUCTOS ---")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos ORDER BY id")
    productos = cursor.fetchall()
    conn.close()

    if not productos:
        print(Fore.YELLOW + "No hay productos registrados.")
        return

    
    print(Fore.MAGENTA + f"{'ID':<4} {'NOMBRE':<20} {'CANT.':<6} {'PRECIO':<8} {'CATEGORÍA':<15}")
    print(Fore.MAGENTA + "-" * 60)
    for p in productos:
        print(f"{p['id']:<4} {p['nombre']:<20} {p['cantidad']:<6} ${p['precio']:<8.2f} {p['categoria']:<15}")

def actualizar_producto():
    """Solicita un ID y actualiza los datos de ese producto."""
    print(Fore.CYAN + "\n--- ACTUALIZAR PRODUCTO ---")
    try:
        id_producto = int(input("Ingresa el ID del producto a actualizar: "))
        conn = get_db_connection()
        cursor = conn.cursor()

        
        cursor.execute("SELECT * FROM productos WHERE id = ?", (id_producto,))
        producto = cursor.fetchone()
        if not producto:
            print(Fore.RED + "Error: No se encontró un producto con ese ID.")
            conn.close()
            return

        print(Fore.YELLOW + "Deja el campo vacío para mantener el valor actual.")
        nuevo_nombre = input(f"Nuevo nombre ({producto['nombre']}): ").strip()
        nueva_desc = input(f"Nueva descripción ({producto['descripcion']}): ").strip()
        nueva_cant = input(f"Nueva cantidad ({producto['cantidad']}): ").strip()
        nuevo_precio = input(f"Nuevo precio ({producto['precio']}): ").strip()
        nueva_cat = input(f"Nueva categoría ({producto['categoria']}): ").strip()

        
        campos = []
        valores = []
        if nuevo_nombre:
            campos.append("nombre = ?")
            valores.append(nuevo_nombre)
        if nueva_desc:
            campos.append("descripcion = ?")
            valores.append(nueva_desc)
        if nueva_cant:
            try:
                valores.append(int(nueva_cant))
                campos.append("cantidad = ?")
            except ValueError:
                print(Fore.RED + "Cantidad inválida. No se actualizará.")
        if nuevo_precio:
            try:
                valores.append(float(nuevo_precio))
                campos.append("precio = ?")
            except ValueError:
                print(Fore.RED + "Precio inválido. No se actualizará.")
        if nueva_cat:
            campos.append("categoria = ?")
            valores.append(nueva_cat)

        if not campos:
            print(Fore.YELLOW + "No se ingresaron cambios.")
            conn.close()
            return

        valores.append(id_producto)
        query = f"UPDATE productos SET {', '.join(campos)} WHERE id = ?"
        cursor.execute(query, valores)
        conn.commit()
        conn.close()
        print(Fore.GREEN + "¡Producto actualizado con éxito!")
    except ValueError:
        print(Fore.RED + "Error: El ID debe ser un número entero.")
    except sqlite3.Error as e:
        print(Fore.RED + f"Error en la base de datos: {e}")

def eliminar_producto():
    """Elimina un producto de la base de datos según su ID."""
    print(Fore.CYAN + "\n--- ELIMINAR PRODUCTO ---")
    try:
        id_producto = int(input("Ingresa el ID del producto a eliminar: "))
        conn = get_db_connection()
        cursor = conn.cursor()

        
        cursor.execute("SELECT * FROM productos WHERE id = ?", (id_producto,))
        if not cursor.fetchone():
            print(Fore.RED + "Error: No se encontró un producto con ese ID.")
            conn.close()
            return

        confirmacion = input(Fore.YELLOW + f"¿Estás seguro de eliminar el producto {id_producto}? (s/N): ").lower()
        if confirmacion == 's':
            cursor.execute("DELETE FROM productos WHERE id = ?", (id_producto,))
            conn.commit()
            print(Fore.GREEN + "Producto eliminado permanentemente.")
        else:
            print(Fore.YELLOW + "Operación cancelada.")
        conn.close()
    except ValueError:
        print(Fore.RED + "Error: El ID debe ser un número entero.")
    except sqlite3.Error as e:
        print(Fore.RED + f"Error en la base de datos: {e}")


def buscar_producto():
    """Busca productos por ID, nombre o categoría (según elija el usuario)."""
    print(Fore.CYAN + "\n--- BUSCAR PRODUCTO ---")
    print("1. Buscar por ID")
    print("2. Buscar por nombre (coincidencia parcial)")
    print("3. Buscar por categoría (coincidencia parcial)")
    opcion = input("Elige una opción: ").strip()

    conn = get_db_connection()
    cursor = conn.cursor()
    resultados = None

    if opcion == '1':
        try:
            id_buscar = int(input("Ingresa el ID: "))
            cursor.execute("SELECT * FROM productos WHERE id = ?", (id_buscar,))
            resultados = cursor.fetchall()
        except ValueError:
            print(Fore.RED + "ID inválido.")

    elif opcion == '2':
        nombre_buscar = input("Ingresa el nombre (o parte): ").strip()
        cursor.execute("SELECT * FROM productos WHERE nombre LIKE ?", ('%' + nombre_buscar + '%',))
        resultados = cursor.fetchall()

    elif opcion == '3':
        categoria_buscar = input("Ingresa la categoría (o parte): ").strip()
        cursor.execute("SELECT * FROM productos WHERE categoria LIKE ?", ('%' + categoria_buscar + '%',))
        resultados = cursor.fetchall()
    else:
        print(Fore.RED + "Opción no válida.")
        conn.close()
        return

    conn.close()

    if not resultados:
        print(Fore.YELLOW + "No se encontraron productos.")
        return

    
    print(Fore.MAGENTA + f"{'ID':<4} {'NOMBRE':<20} {'CANT.':<6} {'PRECIO':<8} {'CATEGORÍA':<15}")
    print(Fore.MAGENTA + "-" * 60)
    for p in resultados:
        print(f"{p['id']:<4} {p['nombre']:<20} {p['cantidad']:<6} ${p['precio']:<8.2f} {p['categoria']:<15}")

def reporte_stock_bajo():
    """Genera un reporte de productos con cantidad menor o igual a un límite."""
    print(Fore.CYAN + "\n--- REPORTE DE STOCK BAJO ---")
    try:
        limite = int(input("Ingresa la cantidad límite (ej: 5): "))
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE cantidad <= ? ORDER BY cantidad", (limite,))
        productos = cursor.fetchall()
        conn.close()

        if not productos:
            print(Fore.GREEN + f"No hay productos con cantidad menor o igual a {limite}.")
            return

        print(Fore.MAGENTA + f"--- PRODUCTOS CON STOCK <= {limite} ---")
        print(Fore.MAGENTA + f"{'ID':<4} {'NOMBRE':<20} {'CANT.':<6} {'PRECIO':<8} {'CATEGORÍA':<15}")
        print(Fore.MAGENTA + "-" * 60)
        for p in productos:
            # Resaltar en rojo si la cantidad es 0
            if p['cantidad'] == 0:
                print(Fore.RED + f"{p['id']:<4} {p['nombre']:<20} {p['cantidad']:<6} ${p['precio']:<8.2f} {p['categoria']:<15}")
            else:
                print(f"{p['id']:<4} {p['nombre']:<20} {p['cantidad']:<6} ${p['precio']:<8.2f} {p['categoria']:<15}")

    except ValueError:
        print(Fore.RED + "Error: Debes ingresar un número entero.")
    except sqlite3.Error as e:
        print(Fore.RED + f"Error en la base de datos: {e}")



def limpiar_pantalla():
    """Limpia la consola según el sistema operativo."""
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_menu():
    """Muestra el menú principal y gestiona las opciones del usuario."""
    while True:
        limpiar_pantalla()
        print(Fore.GREEN + Style.BRIGHT + "=" * 40)
        print(Fore.GREEN + Style.BRIGHT + "   SISTEMA DE GESTIÓN DE INVENTARIO")
        print(Fore.GREEN + Style.BRIGHT + "=" * 40)
        print(Fore.YELLOW + "1.  Registrar nuevo producto")
        print(Fore.YELLOW + "2.  Visualizar todos los productos")
        print(Fore.YELLOW + "3.  Actualizar un producto (por ID)")
        print(Fore.YELLOW + "4.  Eliminar un producto (por ID)")
        print(Fore.YELLOW + "5.  Buscar producto (ID, Nombre o Categoría)")
        print(Fore.YELLOW + "6.  Reporte de stock bajo (por cantidad límite)")
        print(Fore.RED + "7.  Salir del programa")
        print(Fore.GREEN + "=" * 40)

        opcion = input("👉 Elige una opción: ").strip()

        
        opciones = {
            '1': registrar_producto,
            '2': visualizar_productos,
            '3': actualizar_producto,
            '4': eliminar_producto,
            '5': buscar_producto,
            '6': reporte_stock_bajo,
        }

        if opcion in opciones:
            opciones[opcion]()
            input(Fore.CYAN + "\nPresiona Enter para continuar...")
        elif opcion == '7':
            print(Fore.GREEN + "¡Hasta luego!")
            break
        else:
            print(Fore.RED + "Opción no válida. Intenta de nuevo.")
            input(Fore.CYAN + "Presiona Enter para continuar...")


if __name__ == "__main__":
    crear_tabla()
    mostrar_menu()