import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import bcrypt

# --- Conexión a la base de datos ---
# Aquí nos conectamos a MySQL usando tu usuario y base inventario_db
conn = mysql.connector.connect(
    host="localhost",
    user="ariel",
    password="1234",
    database="inventario_db"
)
cursor = conn.cursor()

# ===== Requerimiento N°6: Registro de Auditoría =====
# Se crea la tabla auditoria para almacenar las acciones realizadas en el sistema
# --- Crear tabla auditoria si no existe ---
def crear_tabla_auditoria():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS auditoria (
            id INT AUTO_INCREMENT PRIMARY KEY,
            usuario VARCHAR(100) NOT NULL,
            accion VARCHAR(255) NOT NULL,
            detalle TEXT,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip VARCHAR(50)
        )
    """)
    conn.commit()

crear_tabla_auditoria()   # se ejecuta al inicio

# ===== Requerimiento N°6: Registro de Auditoría =====
# Cada acción crítica (crear, eliminar, modificar, activar/desactivar) se guarda
def registrar_auditoria(usuario, accion, detalle, ip="127.0.0.1"):
    cursor.execute(
        "INSERT INTO auditoria (usuario, accion, detalle, ip) VALUES (%s, %s, %s, %s)",
        (usuario, accion, detalle, ip)
    )
    conn.commit()

# --- Ventana principal ---
root = tk.Tk()
root.title("Gestión de Usuarios y Roles")
root.geometry("700x500")          # tamaño de la ventana
root.configure(bg="#e6f2ff")      # color de fondo

# --- Funciones de los botones ---
def guardar_usuario():
    """Guardar un nuevo usuario en la tabla con contraseña encriptada"""
    nombre = entry_nombre.get()
    rol = entry_rol.get()
    correo = entry_correo.get()
    contraseña = entry_contraseña.get()

    if not nombre or not rol or not correo or not contraseña:
        messagebox.showwarning("Campos vacíos", "Completa todos los campos.")
        return

    # Encriptar la contraseña con bcrypt
    hashed = bcrypt.hashpw(contraseña.encode('utf-8'), bcrypt.gensalt())

    # Insertar usuario en la tabla
    cursor.execute(
        "INSERT INTO usuarios (nombre_apellido, rol, correo, contraseña) VALUES (%s, %s, %s, %s)",
        (nombre, rol, correo, hashed.decode('utf-8'))
    )
    conn.commit()

    # Registrar acción en auditoría
    registrar_auditoria("admin", "Crear usuario", f"Usuario {nombre} creado con rol {rol}")

    mostrar_usuarios()
    limpiar_campos()

    if not nombre or not rol or not correo or not contraseña:
        messagebox.showwarning("Campos vacíos", "Completa todos los campos.")
        return

###### Requerimiento N°2 ################
    # Encriptar la contraseña con bcrypt
    hashed = bcrypt.hashpw(contraseña.encode('utf-8'), bcrypt.gensalt())

    cursor.execute(
        "INSERT INTO usuarios (nombre_apellido, rol, correo, contraseña) VALUES (%s, %s, %s, %s)",
        (nombre, rol, correo, hashed.decode('utf-8'))
    )
    conn.commit()
    mostrar_usuarios()
    limpiar_campos()


def eliminar_usuario():
    """Eliminar un usuario usando su ID"""
    usuario_id = entry_id.get()
    if not usuario_id:
        messagebox.showwarning("Campos vacíos", "Debes ingresar el ID del usuario a eliminar.")
        return
    cursor.execute("DELETE FROM usuarios WHERE id=%s", (usuario_id,))
    conn.commit()
    mostrar_usuarios()

def modificar_usuario():
    """Modificar datos de un usuario existente"""
    usuario_id = entry_id.get()
    nombre = entry_nombre.get()
    rol = entry_rol.get()
    correo = entry_correo.get()
    contraseña = entry_contraseña.get()

    if not usuario_id:
        messagebox.showwarning("Campos vacíos", "Debes ingresar el ID del usuario a modificar.")
        return

    cursor.execute("UPDATE usuarios SET nombre_apellido=%s, rol=%s, correo=%s, contraseña=%s WHERE id=%s",
                   (nombre, rol, correo, contraseña, usuario_id))
    conn.commit()
    mostrar_usuarios()

def mostrar_usuarios():
    """Mostrar todos los usuarios en la tabla Treeview"""
    for row in tree.get_children():
        tree.delete(row)
    cursor.execute("SELECT id, nombre_apellido, rol, correo, contraseña, activo FROM usuarios")
    for usuario in cursor.fetchall():
        # usuario es una tupla (id, nombre, rol, correo, contraseña, activo)
        id, nombre, rol, correo, contraseña, activo = usuario
        tree.insert("", tk.END, values=(id, nombre, rol, correo, "Privado", activo))

def limpiar_campos():
    """Vaciar todos los campos de entrada después de una acción"""
    entry_id.delete(0, tk.END)
    entry_nombre.delete(0, tk.END)
    entry_rol.delete(0, tk.END)
    entry_correo.delete(0, tk.END)
    entry_contraseña.delete(0, tk.END)

def cambiar_estado_usuario():
    """Activar o desactivar un usuario según su estado actual"""
    usuario_id = entry_id.get()
    if not usuario_id:
        messagebox.showwarning("Campos vacíos", "Debes ingresar el ID del usuario.")
        return

    # Consultar estado actual
    cursor.execute("SELECT activo FROM usuarios WHERE id=%s", (usuario_id,))
    resultado = cursor.fetchone()
    if not resultado:
        messagebox.showwarning("No encontrado", "No existe un usuario con ese ID.")
        return

    estado_actual = resultado[0]
    nuevo_estado = 0 if estado_actual == 1 else 1  # alterna entre activo/inactivo

    cursor.execute("UPDATE usuarios SET activo=%s WHERE id=%s", (nuevo_estado, usuario_id))
    conn.commit()

    estado_texto = "Inactivado" if nuevo_estado == 0 else "Activado"
    messagebox.showinfo("Estado cambiado", f"El usuario ha sido {estado_texto}.")
    mostrar_usuarios()
    limpiar_campos()


def eliminar_usuario():
    """Eliminar un usuario usando su ID"""
    usuario_id = entry_id.get()
    if not usuario_id:
        messagebox.showwarning("Campos vacíos", "Debes ingresar el ID del usuario a eliminar.")
        return
    cursor.execute("DELETE FROM usuarios WHERE id=%s", (usuario_id,))
    conn.commit()
    mostrar_usuarios()
    limpiar_campos()   # <-- limpiar al final

def modificar_usuario():
    """Modificar datos de un usuario existente"""
    usuario_id = entry_id.get()
    nombre = entry_nombre.get()
    rol = entry_rol.get()
    correo = entry_correo.get()
    contraseña = entry_contraseña.get()

    if not usuario_id:
        messagebox.showwarning("Campos vacíos", "Debes ingresar el ID del usuario a modificar.")
        return

    cursor.execute("UPDATE usuarios SET nombre_apellido=%s, rol=%s, correo=%s, contraseña=%s WHERE id=%s",
                   (nombre, rol, correo, contraseña, usuario_id))
    conn.commit()
    mostrar_usuarios()
    limpiar_campos()   # <-- limpiar al final

# --- Campos de entrada organizados con grid ---
form_frame = tk.Frame(root, bg="#e6f2ff")
form_frame.pack(pady=10)

tk.Label(form_frame, text="Nombre y Apellido:", bg="#e6f2ff", font=("Arial", 12)).grid(row=1, column=0, sticky="w", padx=5, pady=5)
entry_nombre = tk.Entry(form_frame, width=40)
entry_nombre.grid(row=1, column=1, padx=5, pady=5)

tk.Label(form_frame, text="ID:", bg="#e6f2ff", font=("Arial", 12)).grid(row=0, column=0, sticky="w", padx=5, pady=5)
entry_id = tk.Entry(form_frame, width=20)
entry_id.grid(row=0, column=1, padx=5, pady=5)

tk.Label(form_frame, text="Rol o Cargo:", bg="#e6f2ff", font=("Arial", 12)).grid(row=2, column=0, sticky="w", padx=5, pady=5)

roles = ["mecanico", "bodeguero", "administrador", "dueño del taller", "vendedor"]
entry_rol = ttk.Combobox(form_frame, values=roles, width=28, state="readonly")
entry_rol.grid(row=2, column=1, padx=5, pady=5)
entry_rol.set("Selecciona un rol")  # Texto inicial

tk.Label(form_frame, text="Correo Electrónico:", bg="#e6f2ff", font=("Arial", 12)).grid(row=3, column=0, sticky="w", padx=5, pady=5)
entry_correo = tk.Entry(form_frame, width=40)
entry_correo.grid(row=3, column=1, padx=5, pady=5)

tk.Label(form_frame, text="Contraseña:", bg="#e6f2ff", font=("Arial", 12)).grid(row=4, column=0, sticky="w", padx=5, pady=5)
entry_contraseña = tk.Entry(form_frame, width=30, show="*")
entry_contraseña.grid(row=4, column=1, padx=5, pady=5)

# --- Botones en una fila ---
button_frame = tk.Frame(root, bg="#e6f2ff")
button_frame.pack(pady=10)

tk.Button(button_frame, text="Guardar", bg="#4CAF50", fg="white", command=guardar_usuario).grid(row=0, column=0, padx=10)
tk.Button(button_frame, text="Eliminar", bg="#f44336", fg="white", command=eliminar_usuario).grid(row=0, column=1, padx=10)
tk.Button(button_frame, text="Modificar", bg="#2196F3", fg="white", command=modificar_usuario).grid(row=0, column=2, padx=10)
tk.Button(button_frame, text="Activar/Desactivar", bg="#FF9800", fg="white", command=cambiar_estado_usuario).grid(row=0, column=3, padx=10)

# --- Tabla de usuarios debajo ---
tree = ttk.Treeview(root, columns=("ID", "Nombre", "Rol", "Correo", "Contraseña", "Activo"), show="headings")

# Definir encabezados
for col in ("ID", "Nombre", "Rol", "Correo", "Contraseña", "Activo"):
    tree.heading(col, text=col)

# Ajustar ancho de columnas
tree.column("ID", width=50)
tree.column("Nombre", width=150)
tree.column("Rol", width=100)
tree.column("Correo", width=180)
tree.column("Contraseña", width=120)
tree.column("Activo", width=60)

# Mostrar la tabla en la ventana
tree.pack(fill="both", expand=True, pady=10)

# Llamamos a la función para mostrar usuarios al inicio
mostrar_usuarios()

# --- Ejecutar la ventana ---
root.mainloop()