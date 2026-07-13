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
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
# NUEVO IMPORT: Traemos las clases exactas para los mensajes
from langchain_core.messages import SystemMessage, HumanMessage

# 2. Configurar la IA local
llm = ChatOllama(model="llama3.1", temperature=0)

# 3. Configurar las herramientas
buscador = DuckDuckGoSearchRun()
herramientas = [buscador]

# 4. Inicializar la memoria
memoria = MemorySaver()

# 5. EL RELOJ INTERNO
fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d")
instrucciones_sistema = f"""Eres un investigador experto y preciso. 
La fecha de hoy es exactamente: {fecha_actual}. 
Utiliza siempre esta fecha como tu punto de referencia absoluto en el tiempo para calcular edades o saber si un evento ya ha pasado."""

# 6. Construir el Grafo (¡Limpio, sin argumentos raros para evitar errores!)
agente = create_react_agent(
    llm, 
    herramientas, 
    checkpointer=memoria
)

# 7. Función para interactuar
def preguntar_al_agente(pregunta, id_sesion="chat_reloj"):
    print(f"\n[USUARIO]: {pregunta}")
    print("-" * 50)
    
    configuracion = {
        "configurable": {
            "project_name": "Mi_Primer_Agente",
            "thread_id": id_sesion
        },
        "run_name": "Ejecucion_Con_Reloj"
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
                busqueda = mensaje.tool_calls[0]['args']
                print(f"[PENSANDO] Buscando en internet: {busqueda}")
            elif mensaje.content:
                print(f"\n[RESPUESTA FINAL]:\n{mensaje.content}")
                
        elif mensaje.type == "tool":
            print(f"[INTERNET] Analizando resultados...")

# ========================================================
# PRUEBA: Comprobando la memoria y el reloj a la vez
# ========================================================
preguntar_al_agente("¿Quién ganó el mundial de fútbol masculino en 2022?")
preguntar_al_agente("¿Y cuántos años tiene su jugador estrella hoy en día?")