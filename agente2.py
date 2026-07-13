import sys
import os
import datetime
from dotenv import load_dotenv

# 1. Variables de entorno
load_dotenv()  # Carga las variables desde el archivo .env

os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_ENDPOINT"] = os.getenv("LANGCHAIN_ENDPOINT")
os.environ["LANGCHAIN_PROJECT"] = "Mi_Primer_Agente"

sys.stdout.reconfigure(encoding='utf-8')

from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
# Importamos las clases de mensajes para la solución universal
from langchain_core.messages import SystemMessage, HumanMessage

# 2. Configurar la IA local
llm = ChatOllama(model="llama3.1", temperature=0)

# ==========================================
# 3. CREAR NUESTRA HERRAMIENTA PERSONALIZADA
# ==========================================
@tool
def leer_archivo(ruta_archivo: str) -> str:
    """Usa esta herramienta cuando necesites leer el contenido de un archivo de texto en el ordenador."""
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error al leer el archivo: {e}"

# Le damos nuestra herramienta al agente
herramientas = [leer_archivo]

# 4. Construir el Grafo (Limpio, sin state_modifier)
agente = create_react_agent(llm, herramientas)

# 5. EL RELOJ INTERNO
fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d")
instrucciones_sistema = f"Eres un asistente técnico útil. Ten en cuenta que la fecha de hoy es {fecha_actual}."

# 6. Función para interactuar
def preguntar_al_agente(pregunta):
    print(f"\n[USUARIO]: {pregunta}")
    print("-" * 50)
    
    configuracion = {
        "configurable": {"project_name": "Mi_Primer_Agente"},
        "run_name": "Ejecucion_Archivo_Local"
    }
    
    # INYECCIÓN A PRUEBA DE BALAS: Metemos el reloj como mensaje del sistema
    mensajes_a_enviar = [
        SystemMessage(content=instrucciones_sistema),
        HumanMessage(content=pregunta)
    ]
    
    for paso in agente.stream({"messages": mensajes_a_enviar}, config=configuracion, stream_mode="values"):
        mensaje = paso["messages"][-1]
        
        if mensaje.type == "ai":
            if hasattr(mensaje, 'tool_calls') and mensaje.tool_calls:
                herramienta_usada = mensaje.tool_calls[0]['name']
                argumentos = mensaje.tool_calls[0]['args']
                print(f"[PENSANDO] Voy a usar la herramienta '{herramienta_usada}' con: {argumentos}")
            elif mensaje.content:
                print(f"\n[RESPUESTA FINAL]:\n{mensaje.content}")
                
        elif mensaje.type == "tool":
            print(f"[SISTEMA] El archivo ha sido leído y el contenido enviado a la IA.")

# ========================================================
# PRUEBA: Leer el archivo local y probar la fecha
# ========================================================
preguntar_al_agente("Dime qué año es actualmente y, tras ello, lee el archivo 'datos.txt' para decirme cuál es el código secreto.")