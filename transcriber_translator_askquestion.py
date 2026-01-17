import streamlit as st
import os
from groq import Groq
from apikey import groq_apikey
from deep_translator import GoogleTranslator

#Creamos una variable de entorno para almacenar nuestra apikey
os.environ['GROQ_API_KEY'] = groq_apikey
client = Groq(
    api_key= os.environ.get("GROQ_API_KEY")
)
st.set_page_config(page_title="Transcriptor y Resumidor de Audio", layout="wide")
st.title("🎙️ Transcripción y Resumen de audio con Groq")

# Inicilizamos variables cen sesion_state si no existen
if "transcribed_text" not in st.session_state:
    st.session_state.transcribed_text = ""
if "summary_text" not in st.session_state:
    st.session_state["summary_text"] = "" # Es lo mismo que translated_summary.summary_text pero con otra notación
if "translated_summary" not in st.session_state:
    st.session_state.translated_summary = ""

# Subimos archivo de audio
#st.session_state
uploaded_file = st.file_uploader("Sube un archivo de audio (MP3)", type=["mp3"])
if uploaded_file and st.button("Procesar Audio"):
    with st.spinner("Transcribiendo el audio..."):
        transcription = client.audio.transcriptions.create(
            file=(uploaded_file.name, uploaded_file.read()),
            model="whisper-large-v3-turbo", # Required model to use for transcription
            response_format="json",
        )
        #print(transcription)
        st.session_state.transcribed_text = transcription.text
        #st.session_state
    
    with st.spinner("Generando Resumen..."):
        prompt = "Write a summary of the provided text. Highlight the main ideas and conclusions concisely.\n" + st.session_state.transcribed_text
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
        )
        st.session_state.summary_text = chat_completion.choices[0].message.content

# Mostrar transcripción si existe
if st.session_state.transcribed_text:
    st.subheader("Transcripción del Audio")
    st.markdown(f"""
                <div style='background-color: #f0f2f6; padding: 15px; border-radius: 10px; font-sizes: 16px; text-align: justify;'>
                  {st.session_state.transcribed_text}
                </div> 
                """, unsafe_allow_html=True)

if st.session_state.summary_text:
    st.subheader("Resumen del Audio")
    st.markdown(f"""
                <div style='background-color: #e8f5e9; padding: 15px; border-radius: 10px; font-sizes: 16px; text-align: justify;'>
                  {st.session_state.summary_text}
                </div> 
                """, unsafe_allow_html=True)

# Traducción del Resumen
st.subheader("Traducción del Resumen")
target_language = st.selectbox("Selecciona un Idiomna",["es", "en", "fr", "pt", "de", "it"], index=0)
if st.button("🔄 Traducir"):
    st.session_state.translated_summary = GoogleTranslator(source="auto", target= target_language).translate(st.session_state.summary_text)

# Mostramos la traducción si existe
if st.session_state.translated_summary:
    st.markdown(f"""
        <div style='background-color: #e3f2fd; padding: 15px; border-radius: 10px; font-size: 16px; text-align: justify;'>
            {st.session_state.translated_summary}
        </div>
    """, unsafe_allow_html=True)

# Chat interactivo sobre la transcripción
st.subheader("Preguntas sobre el Contenido")
user_question = st.text_input("❓ Escribe tu pregunta con respecto al audio")
if st.button("Responder") and st.session_state.transcribed_text:
    chat_response = client.chat.completions.create(
        messages=[
            {"role": "user",
             "content": "Basado en el siguiente texto: " + st.session_state.transcribed_text + "Respondeme concisamente: " + user_question
             }
        ],
        model="llama-3.3-70b-versatile",
    )
    #chat_response
    st.markdown(f""" 
                <div style='background-color: #fff3e0; padding: 15px; border-radius: 10px; font-size: 16px; text-align: justify'>
                {chat_response.choices[0].message.content}
                </div>
                """, unsafe_allow_html=True)

st.success("Proceso completado con éxito")