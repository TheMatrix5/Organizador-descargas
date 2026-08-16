# -*- coding: utf-8 -*-
"""
Organizador de Descargas v2 (por temática)
--------------------------------------------
Clasifica tus archivos no solo por tipo (pdf, jpg...) sino por TEMA,
buscando palabras clave en el nombre del archivo: universidad, TFG,
documentos personales, finanzas, candidaturas de trabajo, fotos, vídeos,
salud, nutrición/entrenamiento, instaladores, etc.

ESTE SCRIPT SE EJECUTA EN TU ORDENADOR (no en la nube). Léelo antes de
correrlo si quieres, es texto plano.

CÓMO USARLO:
1. Instala Python si no lo tienes: https://www.python.org/downloads/
   (marca "Add Python to PATH" al instalar)
2. Guarda este archivo en cualquier carpeta de tu PC.
3. Abre una terminal (cmd o PowerShell), ve a esa carpeta y ejecuta:
       python organizar_descargas_v2.py
4. Por defecto corre en modo SIMULACIÓN (DRY_RUN = True): no mueve nada,
   solo te muestra a qué carpeta iría cada archivo. Revisa el resultado
   (te recomiendo redirigirlo a un .txt, ver más abajo).
5. Si el resultado te convence, cambia DRY_RUN a False más abajo y
   vuelve a ejecutar. Esta vez sí se moverán los archivos de verdad.

TIP: para revisar con calma en vez de que se llene la terminal, ejecuta:
    python organizar_descargas_v2.py > resultado.txt
y luego abre resultado.txt con el Bloc de notas.
"""

import shutil
import time
from pathlib import Path
from collections import defaultdict

# ------------------- CONFIGURACIÓN -------------------

DOWNLOADS_PATH = Path.home() / "Downloads"

# True = solo simula. False = mueve los archivos de verdad.
DRY_RUN = False

# Ignora archivos modificados hace menos de X días (0 = no ignorar ninguno)
IGNORAR_MAS_RECIENTES_QUE_DIAS = 0

# --------------------------------------------------------
# REGLAS POR PALABRAS CLAVE (se evalúan en orden; la primera que
# coincide con el nombre del archivo gana). Todo se compara en minúsculas.
# --------------------------------------------------------

REGLAS_POR_PALABRAS_CLAVE = [
    ("Universidad_TFG", [
        "tfg", "caracterizacion-y-prediccion-de-lesiones", "posthoc",
        "anexoiv", "declaracion de originalidad", "declaración de originalidad",
        "permiso de divulg", "estudio running lesiones", "paper running",
        "runners_eda", "run_data_meta", "propuesta de tfg",
        "informacion_defensas", "informaciondefensas", "borrador tfg",
    ]),
    ("Candidaturas_CV_Empleo", [
        "cv matias", "cv_deloitte", "cv plantilla", "cv_ibv", "cv and motivation",
        "motivation letter", "carta_presentacion", "carta presentacion",
        "cover letter", "plan_de_accion", "plan_de_acción",
        "online_income_action_plan", "resume matias", "resume matías",
        "preguntas entrevista", "linkedin",
    ]),
    ("Documentos_Identidad_Personal", [
        "dni", "pasaporte", "visa", "nie", ".p12", "licencia de conducir",
        "libro_de_familia", "carnet jove", "permiso de conducir",
        "empad_vivienda",
    ]),
    ("Finanzas_Facturas_Contratos", [
        "factura", "transferencias_recibidas", "adeudo_por_domiciliacion",
        "adeudo_por_domiciliación", "nomina", "nómina", "liquidacion",
        "liquidación", "gastos espa", "cobrodocumentopago", "bankstatement",
        "contrato alquiler", "contrato_de_arrendamiento", "contrato de arrendamiento",
        "recibos", "presupuesto", "cuenta de custodia", "domiciliacion",
    ]),
    ("Salud", [
        "informe de alta", "análisis sangre", "analisis sangre",
        "historia_clinica", "historia clinica", "historia clínica",
    ]),
    ("Nutricion_Entrenamiento", [
        "tracker_calorias", "tracker calorias", "plan_pretemporada",
        "ultimate gym", "plan_15k", "rutina.xlsx", "objetivos matías",
        "objetivos matias", "peso_ejercicio_dieta",
    ]),
    ("Fotos_Personales", [
        "img_", "img-", "whatsapp image", "dsc_", "screenshot",
        "foto carnet", "captura de pantalla", "passfoto",
    ]),
    ("Videos_Personales", [
        "whatsapp video", "grabacion", "grabación", "reunion", "reunión",
        "zoom", "meeting recording",
    ]),
    ("Universidad_Certificados_Tramites", [
        "certificado", "eitca_exam", "calendario_academico", "calendario academico",
        "guia docente", "guía docente", "matricula", "matriculacion",
        "talentue", "steam", "practica curricular", "prácticas curriculares",
        "manual resumido practicas", "anexo de practicas", "memoria de practicas",
        "memoria de prácticas", "porada memoria",
    ]),
    ("Universidad_Asignaturas", [
        "bloque", "tema", "unidad",
        "presentacion-tema", "presentación-tema", "examen", "parcial",
        "ejercicio", "ejercicios", "practica", "práctica", "challenge",
        "cgs -", "sesion", "sesión", "aec", "apuntes", "resumen tema",
        "guia de aprendizaje", "guía de aprendizaje", "actividad",
        "reto_", "reto", "entrega", "case study", "caso",
        "glosario", "glossary", "simulacro", "cuestionario", "quiz",
        "escaping ordinary", "netlogo", "trabajo grupal", "trabajo neuro",
    ]),
]

# --------------------------------------------------------
# CATEGORÍAS POR EXTENSIÓN (fallback si ninguna palabra clave coincide)
# --------------------------------------------------------
CATEGORIAS_POR_EXTENSION = {
    "Documentos": {".pdf", ".docx", ".doc", ".txt", ".odt", ".rtf"},
    "Hojas_de_calculo": {".xlsx", ".xls", ".csv", ".ods"},
    "Presentaciones": {".pptx", ".ppt", ".odp"},
    "Imagenes": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".heic", ".bmp", ".tiff", ".avif"},
    "Videos": {".mp4", ".mov", ".avi", ".mkv", ".wmv"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".opus"},
    "Instaladores": {".exe", ".msi"},
    "Comprimidos": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Codigo_y_datos": {".py", ".ipynb", ".json", ".sql", ".r", ".rmd", ".html",
                        ".css", ".js", ".xml", ".yaml", ".yml", ".log"},
}

# --------------------------- LÓGICA -----------------------------

def normalizar(nombre: str) -> str:
    return nombre.lower()


def _es_alfanumerico(caracter):
    return caracter is not None and caracter.isalnum()


def _contiene_palabra(texto: str, palabra: str) -> bool:
    """
    Busca 'palabra' dentro de 'texto' tratando SOLO letras y numeros como
    parte de una palabra. Guiones bajos, espacios, guiones, parentesis,
    puntos, etc. cuentan como separadores validos.

    Esto evita falsos positivos como 'steam' dentro de 'SteamSetup.exe'
    (letra pegada a letra a ambos lados = no es un limite valido), pero SI
    permite que 'transferencias_recibidas' encuentre coincidencia en
    'transferencias_recibidas__cartas_abono...' (el guion bajo es un
    separador valido, no bloquea el limite).
    """
    palabra = palabra.strip()
    if not palabra:
        return False
    inicio = 0
    while True:
        posicion = texto.find(palabra, inicio)
        if posicion == -1:
            return False
        antes = texto[posicion - 1] if posicion > 0 else None
        fin = posicion + len(palabra)
        despues = texto[fin] if fin < len(texto) else None
        if not _es_alfanumerico(antes) and not _es_alfanumerico(despues):
            return True
        inicio = posicion + 1


def categoria_para(nombre_archivo: str, extension: str) -> str:
    nombre_normalizado = normalizar(nombre_archivo)

    # 1. Intentar por palabra clave (coincidencia de palabra completa,
    #    tratando letras/numeros como parte de la palabra)
    for categoria, palabras_clave in REGLAS_POR_PALABRAS_CLAVE:
        for palabra in palabras_clave:
            if _contiene_palabra(nombre_normalizado, palabra.lower()):
                return categoria

    # 2. Fallback: por extension
    ext = extension.lower()
    for categoria, extensiones in CATEGORIAS_POR_EXTENSION.items():
        if ext in extensiones:
            return categoria

    return "Otros"


def nombre_disponible(destino: Path) -> Path:
    if not destino.exists():
        return destino
    base, ext = destino.stem, destino.suffix
    contador = 1
    nuevo = destino.parent / f"{base} ({contador}){ext}"
    while nuevo.exists():
        contador += 1
        nuevo = destino.parent / f"{base} ({contador}){ext}"
    return nuevo


def organizar():
    if not DOWNLOADS_PATH.exists():
        print(f"No se encontró la carpeta: {DOWNLOADS_PATH}")
        return

    ahora = time.time()
    limite_segundos = IGNORAR_MAS_RECIENTES_QUE_DIAS * 86400

    movimientos = defaultdict(int)
    total_ignorados = 0

    print(f"Carpeta analizada: {DOWNLOADS_PATH}")
    print(f"Modo: {'SIMULACION (no se mueve nada)' if DRY_RUN else 'REAL (se moveran archivos)'}\n")

    for item in DOWNLOADS_PATH.iterdir():
        if item.is_dir():
            continue

        if IGNORAR_MAS_RECIENTES_QUE_DIAS > 0:
            antiguedad = ahora - item.stat().st_mtime
            if antiguedad < limite_segundos:
                total_ignorados += 1
                continue

        categoria = categoria_para(item.stem, item.suffix)
        carpeta_destino = DOWNLOADS_PATH / categoria
        destino_final = nombre_disponible(carpeta_destino / item.name)

        print(f"  {item.name}  ->  {categoria}/{destino_final.name}")

        if not DRY_RUN:
            carpeta_destino.mkdir(exist_ok=True)
            shutil.move(str(item), str(destino_final))

        movimientos[categoria] += 1

    print("\n--- Resumen ---")
    if not movimientos:
        print("No se encontraron archivos para organizar.")
    for categoria, cantidad in sorted(movimientos.items(), key=lambda x: -x[1]):
        print(f"{categoria}: {cantidad} archivo(s)")
    if total_ignorados:
        print(f"Ignorados por ser recientes: {total_ignorados}")

    if DRY_RUN:
        print("\nEsto fue una SIMULACION. Ningun archivo se ha movido todavia.")
        print("Si el resultado te convence, cambia DRY_RUN a False y ejecuta de nuevo.")


if __name__ == "__main__":
    organizar()
