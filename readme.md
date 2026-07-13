# 🤖 LangGraph Autonomous Agents Suite

Este repositorio contiene una colección de flujos de trabajo de Inteligencia Artificial orquestados con **LangGraph**, ejecutando modelos locales mediante **Ollama** y monitorizados a través de **LangSmith**.

El objetivo de esta suite es demostrar la creación de arquitecturas multi-agente, el uso de herramientas externas (búsquedas web, lectura de archivos locales) y la implementación de sistemas de validación (Human-in-the-loop).

---

## ⚙️ Requisitos e Instalación

Para hacer funcionar cualquiera de estos agentes en tu equipo local, sigue estos pasos:

1. **Entorno Base:** Asegúrate de tener Python 3.11 o superior instalado.
2. **Motor de IA Local:** Debes tener instalado y en ejecución [Ollama](https://ollama.com/) con el modelo `llama3.1` descargado en tu máquina.
3. **Dependencias:** Instala las librerías necesarias ejecutando el siguiente comando en tu terminal:
   ```bash
   pip install langchain langchain-ollama langchain-community langgraph duckduckgo-search python-dotenv

4.Renombrar el archivo .env.example a .env y añadir tu API Key de LangSmith.


Contenido del repo (Scripts)
1. agencia.py (Agencia Secreta OSINT)
Despliega un complejo equipo de 5 agentes cognitivos especializados (Analista, Espía, Verificador, Criptógrafo y Archivero) diseñados para automatizar la labor forense digital (OSINT).

¿Qué hace? El sistema evalúa una orden, busca información oficial y extraoficial en internet simultáneamente mediante DuckDuckGo, y cruza las fuentes para verificar su veracidad.

Sistemas de seguridad: Incluye un nodo de auditoría que rechaza información basura (mitigando alucinaciones) y requiere obligatoriamente validación humana (Human-in-the-loop) en la terminal antes de autorizar la escritura del informe final en el disco duro (TOP_SECRET.txt).


2. equipo.py (Agente Periodístico Multidisciplinar)
Arquitectura de trabajo colaborativo que divide un proceso de redacción entre dos agentes distintos para garantizar la exactitud de los datos.

¿Qué hace? Un agente Investigador se encarga exclusivamente de deducir los mejores términos de búsqueda y extraer datos en crudo de internet. Posteriormente, le pasa el contexto a un agente Redactor, que tiene instrucciones estrictas de elaborar un artículo estructurado basándose única y exclusivamente en la información proporcionada por su compañero, bloqueando la invención de datos.

Genera como resultado un archivo llamado articulo_final.txt.


3. agente.py (Asistente Local con Memoria y Herramientas)
Demostración de un agente React conversacional con acceso controlado a los recursos del sistema operativo local.

¿Qué hace? Utiliza MemorySaver para recordar el contexto de la conversación a lo largo de la sesión e integra el reloj interno del sistema para ser consciente del paso del tiempo.

Herramientas custom: Cuenta con una herramienta programada a medida (@tool leer_archivo) que permite al LLM romper la barrera del chat y leer de forma autónoma el contenido de documentos de texto físicos alojados en el ordenador del usuario cuando necesita contexto adicional.