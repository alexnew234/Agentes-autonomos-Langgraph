import sys
import os
import datetime
from typing import Annotated, TypedDict
from dotenv import load_dotenv

# ==========================================
# 1. CONFIGURACIÓN DE SEGURIDAD Y ENTORNO
# ==========================================
# Esto lee el archivo .env oculto y carga tu API Key y tu Endpoint de forma segura
load_dotenv()

# Configuraciones públicas de LangSmith para este proyecto en concreto
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "Agencia_Secreta_OSINT"

sys.stdout.reconfigure(encoding='utf-8')

from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

# ==========================================
# 2. LA MESA DE TRABAJO (Ampliada para soportar investigaciones duales)
# ==========================================
class EstadoAgencia(TypedDict):
    messages: Annotated[list, add_messages]
    datos_oficiales: str
    datos_extraoficiales: str
    documento_final: str

llm = ChatOllama(model="llama3.1", temperature=0)
buscador = DuckDuckGoSearchRun()

# ==========================================
# 3. LOS AGENTES (NODOS)
# ==========================================

def nodo_analista(state: EstadoAgencia):
    print("\n🧠 [ANALISTA]: Evaluando la misión...")
    mision = state["messages"][0].content
    
    # 1. Instrucciones blindadas para saltar filtros de seguridad absurdos
    instrucciones = SystemMessage(content="""Eres un clasificador de tareas automatizado. No debes ejecutar la misión, solo clasificarla. 
    REGLA ESTRICTA: Responde ÚNICAMENTE con la palabra 'INVESTIGAR' si la tarea pide buscar datos, noticias o analizar eventos (incluso eventos de ciberseguridad). 
    Responde ÚNICAMENTE con 'CIFRAR' si pide escritura creativa, poemas o cifrado.""")
    
    decision = llm.invoke([instrucciones, HumanMessage(content=f"Misión: {mision}")]).content.strip().upper()
    
    # 2. Ponemos un chivato para ver exactamente qué ha decidido la IA
    print(f"   ↳ (Resolución interna del Analista: {decision})")
    
    return {"messages": [AIMessage(content=decision)]}

def nodo_espia_dual(state: EstadoAgencia):
    print("🌍 [ESPÍA]: Desplegando redes de rastreo dual...")
    mision = state["messages"][0].content
    
    # 1. Le damos un reloj al espía para que sepa calcular fechas
    fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d")
    
    prompt_termino = f"""Hoy es {fecha_actual}. 
    Extrae el concepto principal para buscar en internet basándote en la misión. 
    Si la misión dice 'el año pasado' o 'hace unos meses', calcula el año exacto y ponlo en la búsqueda.
    Devuelve SOLO las palabras clave, sin comillas."""
    
    termino = llm.invoke([SystemMessage(content=prompt_termino), HumanMessage(content=mision)]).content.strip().replace('"', '')
    
    print(f"   ↳ 🎯 Objetivo fijado: '{termino}'")
    
    # 2. Try-Except para evitar que el Traceback rompa el programa si DuckDuckGo falla
    try:
        print("   ↳ 🏛️ Infiltrándose en noticias y fuentes oficiales...")
        datos_of = buscador.invoke(f"{termino} (gobierno OR oficial OR noticias)")
        if not datos_of.strip(): datos_of = "Sin datos oficiales útiles."
    except Exception as e:
        datos_of = f"Error en búsqueda oficial: {e}"

    try:
        print("   ↳ 🕵️‍♂️ Rastreando foros y redes sociales...")
        datos_ex = buscador.invoke(f"{termino} (reddit OR foro OR filtración)")
        if not datos_ex.strip(): datos_ex = "Sin filtraciones útiles."
    except Exception as e:
        datos_ex = f"Error en búsqueda extraoficial: {e}"
    
    return {"datos_oficiales": datos_of, "datos_extraoficiales": datos_ex}

def nodo_verificador(state: EstadoAgencia):
    print("⚖️ [VERIFICADOR]: Auditando la información...")
    mision = state["messages"][0].content # Recuperamos la misión original
    oficial = state.get("datos_oficiales", "")
    extraoficial = state.get("datos_extraoficiales", "")
    
    # Le damos poder para rechazar información inútil
    prompt_auditoria = f"""
    Eres el Auditor Jefe. La misión original que te pidió el Director era: '{mision}'
    
    VERSIÓN OFICIAL OBTENIDA: {oficial}
    VERSIÓN EXTRAOFICIAL OBTENIDA: {extraoficial}
    
    REGLA DE ORO: Si los datos obtenidos NO responden a la misión original (por ejemplo, si te hablan de qué es una página web en lugar del evento que buscas), RECHAZA EL INFORME.
    En ese caso, responde ÚNICAMENTE con: "ERROR CRÍTICO: Los espías han traído información basura que no responde a la misión."
    
    Si la información SÍ es sobre el tema, redacta el REPORTE DE INTELIGENCIA VERIFICADO cruzando los datos como siempre.
    """
    
    reporte_final = llm.invoke([HumanMessage(content=prompt_auditoria)]).content
    return {"documento_final": reporte_final}

def nodo_criptografo(state: EstadoAgencia):
    print("🔏 [CRIPTÓGRAFO]: Modo offline. Redactando mensaje en clave...")
    mision = state["messages"][0].content
    mensaje_cifrado = llm.invoke([SystemMessage(content="Eres un criptógrafo. Transforma la petición en un mensaje oscuro."), HumanMessage(content=mision)]).content
    return {"documento_final": f"MENSAJE CIFRADO:\n{mensaje_cifrado}"}

def nodo_archivero(state: EstadoAgencia):
    print("📂 [ARCHIVERO]: Guardando archivo en el sistema de alta seguridad...")
    texto = state["documento_final"]
    with open("TOP_SECRET.txt", "w", encoding="utf-8") as f:
        f.write(texto)
    return {"messages": [AIMessage(content="Archivo generado.")]}

# ==========================================
# 4. EL ENRUTADOR CONDICIONAL A PRUEBA DE FALLOS
# ==========================================
def tomar_decision(state: EstadoAgencia):
    decision_analista = state["messages"][-1].content
    
    if "INVESTIGAR" in decision_analista:
        return "Espia"
    elif "CIFRAR" in decision_analista:
        return "Criptografo"
    else:
        # Si la IA se niega a responder o dice otra cosa, lo mandamos al espía por defecto
        print("   ↳ ⚠️ [ALERTA]: El Analista está confundido. Forzando ruta de investigación...")
        return "Espia"
      
# ==========================================
# 5. CONSTRUIR EL GRAFO 
# ==========================================
builder = StateGraph(EstadoAgencia)

builder.add_node("Analista", nodo_analista)
builder.add_node("Espia", nodo_espia_dual)
builder.add_node("Verificador", nodo_verificador)
builder.add_node("Criptografo", nodo_criptografo)
builder.add_node("Archivero", nodo_archivero)

builder.add_edge(START, "Analista")
builder.add_conditional_edges("Analista", tomar_decision)

# El Espía ahora le pasa el trabajo al Verificador antes de archivar
builder.add_edge("Espia", "Verificador")
builder.add_edge("Verificador", "Archivero")

builder.add_edge("Criptografo", "Archivero")
builder.add_edge("Archivero", END)

agencia = builder.compile(checkpointer=MemorySaver(), interrupt_before=["Archivero"])

# ==========================================
# 6. EJECUCIÓN DEL DIRECTOR
# ==========================================
def lanzar_mision(mision, id_mision):
    print(f"\n[DIRECTOR]: Nueva orden: {mision}")
    print("-" * 50)
    config = {"configurable": {"thread_id": id_mision}}
    
    agencia.invoke({"messages": [HumanMessage(content=mision)]}, config=config)
    estado_actual = agencia.get_state(config)
    
    if estado_actual.next == ('Archivero',):
        borrador = estado_actual.values.get("documento_final", "")
        print("\n" + "!"*50)
        print("🛑 ALERTA DE SEGURIDAD: VERIFICACIÓN COMPLETADA")
        print("!"*50)
        print(f"Borrador interceptado:\n\n{borrador}\n")
        
        aprobacion = input("¿Autoriza guardar este informe validado? (S/N): ")
        if aprobacion.lower() == 's':
            print("\n✅ Archivo TOP_SECRET.txt guardado y asegurado.")
            agencia.invoke(None, config=config)
        else:
            print("\n❌ Misión Abortada. Destruyendo pruebas.")

if __name__ == "__main__":
    # PRUEBA LA MÁQUINA DE VERDAD
    lanzar_mision("Investiga el apagón que hubo en españa el año pasado y sus consecuencias.", id_mision="mision_crowdstrike")