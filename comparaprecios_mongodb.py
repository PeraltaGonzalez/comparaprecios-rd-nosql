import tkinter as tk
from tkinter import ttk, messagebox
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["ComparaPreciosRD"]

productos_col = db["productos"]
precios_col = db["precios"]


def buscar_productos():
    texto = entrada_busqueda.get().strip()

    lista_productos.delete(0, tk.END)

    filtro = {}
    if texto:
        filtro = {
            "nombre": {
                "$regex": texto,
                "$options": "i"
            }
        }

    productos = list(productos_col.find(filtro, {"_id": 0}))

    if not productos:
        lista_productos.insert(tk.END, "No se encontraron productos")
        return

    for producto in productos:
        lista_productos.insert(
            tk.END,
            f'{producto["codigo"]} - {producto["nombre"]}'
        )


def mostrar_precios(event):
    seleccion = lista_productos.curselection()

    if not seleccion:
        return

    texto = lista_productos.get(seleccion[0])

    if texto == "No se encontraron productos":
        return

    codigo = texto.split(" - ")[0]

    producto = productos_col.find_one(
        {"codigo": codigo},
        {"_id": 0}
    )

    if not producto:
        messagebox.showerror("Error", "Producto no encontrado en MongoDB")
        return

    titulo_producto.config(text=producto.get("nombre", "Sin nombre"))
    detalle_producto.config(
        text=f'Marca: {producto.get("marca", "N/A")} | Categoría: {producto.get("categoria", "N/A")}'
    )

    for item in tabla_precios.get_children():
        tabla_precios.delete(item)

    precios = list(precios_col.find(
        {"codigo_producto": codigo},
        {"_id": 0}
    ).sort("precio", 1))

    if not precios:
        tabla_precios.insert(
            "",
            tk.END,
            values=("Sin datos", "N/A", "No hay precios registrados")
        )
        return

    for index, precio in enumerate(precios):
        estado = "Mejor precio" if index == 0 else "Precio regular"

        tabla_precios.insert(
            "",
            tk.END,
            values=(
                precio.get("supermercado", "N/A"),
                f'RD$ {precio.get("precio", "N/A")}',
                estado
            )
        )


ventana = tk.Tk()
ventana.title("ComparaPrecios RD - MongoDB")
ventana.geometry("800x530")
ventana.configure(bg="#f4f6f5")

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    font=("Arial", 11),
    rowheight=32,
    background="white",
    fieldbackground="white"
)

style.configure(
    "Treeview.Heading",
    font=("Arial", 11, "bold"),
    background="#2e7d32",
    foreground="white"
)

header = tk.Frame(ventana, bg="#2e7d32", height=75)
header.pack(fill="x")

titulo = tk.Label(
    header,
    text="ComparaPrecios RD",
    bg="#2e7d32",
    fg="white",
    font=("Arial", 22, "bold")
)
titulo.pack(pady=18)

contenedor = tk.Frame(ventana, bg="#f4f6f5")
contenedor.pack(fill="both", expand=True, padx=20, pady=20)

label_busqueda = tk.Label(
    contenedor,
    text="Buscar producto",
    bg="#f4f6f5",
    fg="#333",
    font=("Arial", 13, "bold")
)
label_busqueda.pack(anchor="w")

entrada_busqueda = tk.Entry(
    contenedor,
    font=("Arial", 13),
    relief="solid",
    bd=1
)
entrada_busqueda.pack(fill="x", pady=8)
entrada_busqueda.bind("<KeyRelease>", lambda event: buscar_productos())

lista_productos = tk.Listbox(
    contenedor,
    height=8,
    font=("Arial", 12),
    bd=1,
    relief="solid"
)
lista_productos.pack(fill="x", pady=8)
lista_productos.bind("<<ListboxSelect>>", mostrar_precios)

titulo_producto = tk.Label(
    contenedor,
    text="Seleccione un producto",
    bg="#f4f6f5",
    fg="#2e7d32",
    font=("Arial", 16, "bold")
)
titulo_producto.pack(anchor="w", pady=(15, 2))

detalle_producto = tk.Label(
    contenedor,
    text="",
    bg="#f4f6f5",
    fg="#555",
    font=("Arial", 11)
)
detalle_producto.pack(anchor="w", pady=(0, 10))

tabla_precios = ttk.Treeview(
    contenedor,
    columns=("supermercado", "precio", "estado"),
    show="headings"
)

tabla_precios.heading("supermercado", text="Supermercado")
tabla_precios.heading("precio", text="Precio")
tabla_precios.heading("estado", text="Estado")

tabla_precios.column("supermercado", width=260)
tabla_precios.column("precio", width=150)
tabla_precios.column("estado", width=220)

tabla_precios.pack(fill="both", expand=True)

buscar_productos()

ventana.mainloop()