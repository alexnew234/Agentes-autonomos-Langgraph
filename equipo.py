import sys
import os
from typing import Annotated, TypedDict
from dotenv import load_dotenv

load_dotenv()

# Configuraciones de LangSmith que NO son secretas (las dejamos aquí)
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "Agente_Multidisciplinar"

sys.stdout.reconfigure(encoding='utf-8')

from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

# ==========================================
# 2. DEFINIR LA "MESA DE TRABAJO" (EL ESTADO)
# ==========================================
# Todos los agentes compartirán esta lista de mensajes
class EstadoEquipo(TypedDict):
    messages: Annotated[list, add_messages]

# ==========================================
# 3. MODELOS Y HERRAMIENTAS
# ==========================================
llm = ChatOllama(model="llama3.1", temperature=0)
buscador = DuckDuckGoSearchRun()

# ==========================================
# 4. TRABAJADOR 1: EL INVESTIGADOR
# ==========================================
def nodo_investigador(state: EstadoEquipo):
    print("\n🕵️ [INVESTIGADOR]: Analizando qué buscar...")
    tema_usuario = state["messages"][0].content
    
    prompt_busqueda = [
        SystemMessage(content="Devuelve ÚNICAMENTE el término de búsqueda más corto y relevante en DuckDuckGo. Nada de explicaciones."), 
        HumanMessage(content=tema_usuario)
    ]
    termino = llm.invoke(prompt_busqueda).content.strip()
    
    print(f"🌍 [INTERNET]: Descargando datos sobre '{termino}'...")
    datos_crudos = buscador.invoke(termino)
    
    # Imprimimos los primeros 300 caracteres para ver si internet nos ha dado algo
    print(f"\n--- CHIVATO DE INTERNET ---\n{datos_crudos[:300]}...\n---------------------------\n")
    
    # Si internet falla y devuelve vacío, le damos un texto por defecto
    if not datos_crudos.strip():
        datos_crudos = "Error de conexión: No se pudo obtener información de internet."
        
    mensaje_investigador = AIMessage(content=f"DATOS OBTENIDOS POR EL INVESTIGADOR:\n{datos_crudos}")
    return {"messages": [mensaje_investigador]}

# ==========================================
# 5. TRABAJADOR 2: EL REDACTOR
# ==========================================
def nodo_redactor(state: EstadoEquipo):
    print("✍️ [REDACTOR]: Recibidos los datos en crudo. Redactando el artículo final...")
    
    # Rescatamos qué pidió el jefe y qué encontró el investigador
    tema_solicitado = state["messages"][0].content
    datos_investigador = state["messages"][-1].content
    
    # Creamos un prompt específico donde TÚ (el humano) le das las órdenes y los datos
    prompt_redactor = f"""
    Eres un periodista experto. Tu jefe te ha pedido escribir sobre: {tema_solicitado}
    
    Aquí tienes los apuntes en bruto que ha conseguido tu compañero investigador:
    {datos_investigador}
    
    Tu tarea: Escribe un artículo profesional, atractivo y bien estructurado (usa viñetas) usando SOLO esos datos.
    No dejes la respuesta en blanco bajo ninguna circunstancia.
    """
    
    # Se lo enviamos obligatoriamente como un HumanMessage para forzarle a responder
    articulo_final = llm.invoke([HumanMessage(content=prompt_redactor)])
    
    return {"messages": [articulo_final]}

# ==========================================
# 6. CONSTRUIR LA CADENA DE MONTAJE (GRAFO)
# ==========================================
builder = StateGraph(EstadoEquipo)

# Añadimos los trabajadores a la oficina
builder.add_node("Investigador", nodo_investigador)
builder.add_node("Redactor", nodo_redactor)

# Trazamos el flujo de trabajo con flechas
builder.add_edge(START, "Investigador") # El inicio va al investigador
builder.add_edge("Investigador", "Redactor") # El investigador se lo pasa al redactor
builder.add_edge("Redactor", END) # El redactor termina el proceso

# Compilamos el equipo
equipo = builder.compile()

# ==========================================
# 7. EJECUCIÓN DEL JEFE (TÚ) Y GUARDADO
# ==========================================
def encargar_tarea(tema, nombre_archivo="articulo_final.txt"):
    print(f"\n[JEFE]: Equipo, quiero un artículo sobre: {tema}")
    print("-" * 50)
    
    configuracion = {"configurable": {"thread_id": "1"}, "run_name": "Ejecucion_Multi_Agente"}
    estado_inicial = {"messages": [HumanMessage(content=tema)]}
    
    # Arrancamos la máquina
    resultado = equipo.invoke(estado_inicial, config=configuracion)
    
    # Extraemos el texto del último mensaje (el del redactor)
    texto_articulo = resultado["messages"][-1].content
    
    # Guardamos el texto en un archivo físico en tu ordenador
    try:
        # Usamos "w" (write) para crear el archivo o sobrescribirlo si ya existe
        # encoding="utf-8" asegura que las tildes y eñes se guarden bien
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto_articulo)
            
        print("\n" + "="*50)
        print(f"✅ ¡TRABAJO TERMINADO! El artículo se ha guardado correctamente como '{nombre_archivo}'.")
        print("Puedes abrir el archivo en la misma carpeta donde está este script.")
        print("="*50)
        
    except Exception as e:
        print(f"\n❌ Ha ocurrido un error al intentar guardar el archivo: {e}")

# ¡Pon a trabajar a tu equipo!
encargar_tarea("Los avances más importantes en inteligencia artificial de los últimos meses.")