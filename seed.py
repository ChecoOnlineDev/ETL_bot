import random
from faker import Faker
from sqlalchemy import create_engine, text

# Configuración
DB_URI = 'postgresql://admin:hola@localhost:5432/xrom_db'
fake = Faker('es_MX') # ¡Datos en español de México! 🇲🇽

def generar_datos_masivos():
    engine = create_engine(DB_URI)
    
    print("🧨 Borrando datos antiguos para empezar limpio...")
    with engine.connect() as conn:
        # Borramos datos en orden para no romper Foreign Keys
        conn.execute(text("TRUNCATE TABLE facturas, clientes RESTART IDENTITY CASCADE;"))
        conn.commit()

    print("🌱 Sembrando nuevos datos...")
    
    # 1. GENERAR CLIENTES
    clientes_ids = []
    lista_inserts_clientes = []
    
    print("   👤 Creando 50 clientes...")
    for i in range(1, 51): # 50 Clientes
        nombre = fake.name()
        email = fake.email()
        # Guardamos la tupla para insertar
        lista_inserts_clientes.append({"nombre": nombre, "email": email})
        clientes_ids.append(i) # Asumimos IDs del 1 al 50 por el Reset Identity

    # Insertamos Clientes masivamente
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO clientes (nombre, email) VALUES (:nombre, :email)"),
            lista_inserts_clientes
        )
        conn.commit()

    # 2. GENERAR FACTURAS
    print("   📄 Generando 500 facturas aleatorias...")
    lista_inserts_facturas = []
    
    for i in range(1, 501):
        # Elegimos un cliente al azar
        cliente_id = random.choice(clientes_ids)
        
        # Generamos datos variados
        folio = f"F-{str(i).zfill(5)}" # Ej: F-00045
        
        # Simulamos realidad:
        # 80% de facturas son montos bajos (100 - 2000)
        # 20% son montos altos para crear VIPs (5000 - 15000)
        if random.random() < 0.8:
            monto = round(random.uniform(100, 2000), 2)
        else:
            monto = round(random.uniform(5000, 15000), 2)
            
        fecha = fake.date_this_year()
        
        lista_inserts_facturas.append({
            "folio": folio,
            "monto": monto,
            "fecha": fecha,
            "id_cliente": cliente_id
        })

    # Insertamos Facturas masivamente
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO facturas (folio, monto, fecha, id_cliente) VALUES (:folio, :monto, :fecha, :id_cliente)"),
            lista_inserts_facturas
        )
        conn.commit()

    print("✅ ¡Listo! Base de datos poblada con éxito.")
    print("   - 50 Clientes creados")
    print("   - 500 Facturas distribuidas")

if __name__ == "__main__":
    generar_datos_masivos()