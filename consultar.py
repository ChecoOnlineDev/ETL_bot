import pandas as pd
from sqlalchemy import create_engine

# Conexión a la BD
DB_URI = 'postgresql://admin:hola@localhost:5432/xrom_db'
engine = create_engine(DB_URI)

def buscar_cliente():
    while True:
        print("\n" + "="*40)
        print("🕵️  SISTEMA DE CONSULTA XROM (SNAPSHOT)")
        print("="*40)
        busqueda = input("Ingresa ID o Nombre del cliente (o 'salir'): ").strip()

        if busqueda.lower() == 'salir':
            break

        # Logica de búsqueda:
        # Si es numero, busca por ID. Si es texto, busca por nombre (parecido a...)
        query = ""
        params = {}
        
        if busqueda.isdigit():
            query = "SELECT * FROM reportes_clientes WHERE id_cliente = %(id)s"
            params = {'id': busqueda}
        else:
            # ILIKE es para buscar mayúsculas/minúsculas sin distinción
            query = "SELECT * FROM reportes_clientes WHERE nombre_cliente ILIKE %(nombre)s"
            params = {'nombre': f"%{busqueda}%"} # El % es para buscar coincidencias parciales

        # LEER (Fíjate que leemos 'reportes_clientes', NO calculamos nada de nuevo)
        try:
            df = pd.read_sql(query, engine, params=params)

            if df.empty:
                print("❌ No se encontró ningún cliente con ese dato.")
            else:
                # Mostrar resultado bonito
                cliente = df.iloc[0] # Tomamos el primero
                print("\n✅ CLIENTE ENCONTRADO:")
                print(f"   Nombre:    {cliente['nombre_cliente']}")
                print(f"   Categoría: {cliente['categoria']}")
                print(f"   Gastado:   ${cliente['total_gastado']}")
                print(f"   Facturas:  {cliente['lista_folios']}") # Aquí verás el array ['F-001', ...]
                print(f"   Data al:   {cliente['ultima_actualizacion']}")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    buscar_cliente()