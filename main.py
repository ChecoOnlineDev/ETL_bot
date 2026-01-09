import pandas as pd
from sqlalchemy import create_engine
import schedule
import time
from datetime import datetime

DB_URI = 'postgresql://admin:hola@localhost:5432/xrom_db'

def run_etl_process():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🕷️  Bot despertando...")
    
    try:
        # 1. CONECTAR
        engine = create_engine(DB_URI)
        
        # 2. EXTRAER (Extract)
        # Leemos las tablas crudas usando SQL directo
        print("   📥 Leyendo datos de Postgres...")
        df_clientes = pd.read_sql("SELECT * FROM clientes", engine)
        df_facturas = pd.read_sql("SELECT * FROM facturas", engine)

        if df_clientes.empty:
            print("   ⚠️ No hay clientes para procesar.")
            return

        # 3. TRANSFORMAR (Transform)
        print("   ⚙️  Procesando información...")
        
        # Unimos Clientes con Facturas (Left Join)
        # Usamos 'id' del cliente y 'id_cliente' de la factura
        df_merged = pd.merge(
            df_clientes, 
            df_facturas, 
            left_on='id', 
            right_on='id_cliente', 
            how='left',
            suffixes=("","_factura") #id , id_factura
        )

        # Agrupamos por ID de cliente para hacer los cálculos
        reporte = df_merged.groupby('id').agg(
            nombre_cliente=('nombre', 'first'),
            # Si el monto es NaN (no tiene facturas), sumamos 0
            total_gastado=('monto', lambda x: x.sum(min_count=0)), 
            # Contamos ids de facturas, ignorando nulos
            cantidad_facturas=('id_factura', 'count'),
            # Creamos una lista con los folios, ignorando los nulos (dropna)
            lista_folios=('folio', lambda x: list(x.dropna()))
        ).reset_index()
        
        # Renombramos la columna 'id' a 'id_cliente' para que coincida con la tabla destino
        reporte.rename(columns={'id': 'id_cliente'}, inplace=True)

        # Lógica de Negocio: Calcular Categoría
        reporte['categoria'] = reporte['total_gastado'].apply(
            lambda x: 'VIP' if x > 10000 else 'Regular'
        )
        
        # Timestamp de actualización
        reporte['ultima_actualizacion'] = datetime.now()

        # 4. CARGAR (Load)
        print(f"   💾 Guardando {len(reporte)} registros en 'reportes_clientes'...")
        
        # 'if_exists="replace"' borra la tabla anterior y crea una nueva (Snapshot)
        # Nota: Postgres maneja la lista de python como ARRAY automáticamente con SQLAlchemy moderno
        reporte.to_sql('reportes_clientes', engine, if_exists='replace', index=False)
        
        print("   ✅ Proceso ETL terminado con éxito.")
        
        # (Opcional) Mostrar una vista previa en consola
        print("\n   --- VISTA PREVIA DEL REPORTE ---")
        print(reporte[['nombre_cliente', 'total_gastado', 'categoria', 'lista_folios']].head())

    except Exception as e:
        print(f"   ❌ Error crítico: {e}")

# --- SCHEDULER (El Bucle Infinito) ---

# Ejecutar inmediatamente al iniciar para probar
run_etl_process()

# Programar para que corra cada 1 minuto (para pruebas rápidas)
schedule.every(1).minutes.do(run_etl_process)

print("\n🤖 Bot iniciado. Presiona CTRL+C para detener.")
while True:
    schedule.run_pending()
    time.sleep(1)