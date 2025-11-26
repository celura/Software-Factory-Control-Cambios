"""
=============================================================
 Proyecto : Control de Cambios
 Archivo  : controlcambios.py
 Autor    : Equipo Electiva de Ing. Software I (
     Lara León Juan David
     Ramirez Collazos Cesar Luis
     Ramos Semanate Herny Fabian
     )
 Fecha    : 2025-11-24
 Versión  : 1.0.0
 Descripción :
     Herramienta para auditar archivos de texto identificando cabezotes,
     métricas básicas y diferencias entre versiones consecutivas.
 Entradas :
     - Ruta del archivo a monitorear (str).
 Salidas  :
     - Métricas impresas en consola y respaldo en pickle de la versión previa.
=============================================================
"""

import os
import difflib
import pickle
from datetime import datetime

# Directorio donde se guardan las versiones previas por archivo
VERSIONS_DIR = '.versions'
HISTORY_DIR = '.history'


def _sanitize_version_name(file_path: str) -> str:
    """Convierte una ruta en un nombre seguro para almacenar la versión."""
    normalized = os.path.abspath(file_path)
    for char in (':', '\\', '/'):  # Normalizar separadores y evitar caracteres inválidos
        normalized = normalized.replace(char, '_')
    return normalized


def _get_version_file_path(file_path: str) -> str:
    os.makedirs(VERSIONS_DIR, exist_ok=True)
    safe_name = _sanitize_version_name(file_path)
    return os.path.join(VERSIONS_DIR, f'{safe_name}.pkl')


def _append_history(file_path: str, log_lines):
    os.makedirs(HISTORY_DIR, exist_ok=True)
    safe_name = _sanitize_version_name(file_path)
    history_path = os.path.join(HISTORY_DIR, f'{safe_name}.txt')
    with open(history_path, 'a', encoding='utf-8') as f:
        f.write('\n'.join(log_lines))
        f.write('\n' + '-' * 80 + '\n')
    return history_path

def detect_structured_header(lines):
    """Valida que el archivo inicie con el cabezote requerido."""
    if len(lines) < 3:
        return False, set()

    first = lines[0].strip()
    second = lines[1].strip()
    third = lines[2].strip()

    if first != '"""':
        return False, set()

    if second != '=============================================================':
        return False, set()

    if not third.startswith('Proyecto :'):
        return False, set()

    end_idx = None
    for idx in range(3, len(lines)):
        if lines[idx].strip() == '"""':
            end_idx = idx
            break

    if end_idx is None:
        return False, set()

    return True, set(range(0, end_idx + 1))


def detect_structured_header_block(lines):
    """Valida que el archivo inicie con un cabezote en bloque estilo Java/JS."""
    if len(lines) < 3:
        return False, set()

    first = lines[0].strip()
    second = lines[1].strip()
    third = lines[2].strip()

    if first != '/*':
        return False, set()

    if second != '=============================================================':
        return False, set()

    if not third.startswith('Proyecto :'):
        return False, set()

    end_idx = None
    for idx in range(3, len(lines)):
        if lines[idx].strip() == '*/':
            end_idx = idx
            break

    if end_idx is None:
        return False, set()

    return True, set(range(0, end_idx + 1))

def load_previous_version(version_path: str):
    """
    Carga la versión anterior del archivo desde el archivo pickle.
    Retorna una lista de líneas o None si no existe.
    """
    if os.path.exists(version_path):
        try:
            with open(version_path, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            print(f"Error al cargar la versión anterior: {e}")
            return None
    return None

def save_current_version(version_path: str, lines):
    """
    Guarda la versión actual del archivo en el archivo pickle.
    """
    try:
        with open(version_path, 'wb') as f:
            pickle.dump(lines, f)
    except Exception as e:
        print(f"Error al guardar la versión actual: {e}")

def analyze_file(file_path):
    """
    Analiza el archivo y retorna métricas:
    - has_header: True si hay un cabezote (primeras líneas son comentarios consecutivos).
    - comment_count: Número de líneas de comentarios.
    - code_lines: Número de líneas de código (no vacías, no comentarios).
    - lines: Lista de líneas del archivo.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"El archivo '{file_path}' no existe.")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    ext = os.path.splitext(file_path)[1].lower()

    if ext == '.py':
        has_header, header_indexes = detect_structured_header(lines)
        single_comment_markers = ['#']
        block_comment_start = None
        block_comment_end = None
    elif ext in ('.java', '.js'):
        has_header, header_indexes = detect_structured_header_block(lines)
        single_comment_markers = ['//']
        block_comment_start = '/*'
        block_comment_end = '*/'
    else:
        has_header = False
        header_indexes = set()
        single_comment_markers = ['#', '//']
        block_comment_start = None
        block_comment_end = None

    comment_count = 0
    code_lines = 0
    in_block_comment = False

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue

        if idx in header_indexes:
            continue

        if in_block_comment:
            comment_count += 1
            if block_comment_end and block_comment_end in stripped:
                in_block_comment = False
            continue

        if block_comment_start and block_comment_start in stripped:
            comment_count += 1
            if not (block_comment_end and block_comment_end in stripped and stripped.find(block_comment_end) > stripped.find(block_comment_start)):
                in_block_comment = True
            continue

        if any(stripped.startswith(marker) for marker in single_comment_markers):
            comment_count += 1
        else:
            code_lines += 1

    return {
        'has_header': has_header,
        'comment_count': comment_count,
        'code_lines': code_lines,
        'lines': lines
    }

def get_last_modified_date(file_path):
    """
    Retorna la fecha de último cambio del archivo en formato legible.
    """
    if not os.path.exists(file_path):
        return "Archivo no encontrado"
    timestamp = os.path.getmtime(file_path)
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

def show_diff(previous_lines, current_lines, file_path):
    """
    Reporta los cambios indicando tipo, líneas afectadas, fecha y contenido.
    Devuelve las líneas impresas para registrarlas en el historial.
    """
    log_lines = []
    if previous_lines is None:
        message = "No hay versión anterior para comparar."
        log_lines.append(message)
        return log_lines
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    matcher = difflib.SequenceMatcher(None, previous_lines, current_lines)
    header = f"Cambios detectados el {timestamp} para '{file_path}':"
    log_lines.append(header)

    has_changes = False
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            continue
        has_changes = True

        prev_range = f"{i1 + 1}-{i2}" if i2 - i1 > 1 else f"{i1 + 1}"
        curr_range = f"{j1 + 1}-{j2}" if j2 - j1 > 1 else f"{j1 + 1}"
        action_line = f"- Acción: {tag.upper()} | Líneas previas {prev_range} -> nuevas {curr_range}"
        log_lines.append(action_line)

        if tag in ('replace', 'delete'):
            for idx in range(i1, i2):
                before_line = f"    - Antes [{idx + 1}]: {previous_lines[idx].rstrip()}"
                log_lines.append(before_line)

        if tag in ('replace', 'insert'):
            for idx in range(j1, j2):
                after_line = f"    + Ahora  [{idx + 1}]: {current_lines[idx].rstrip()}"
                log_lines.append(after_line)

    if not has_changes:
        message = "No se detectaron diferencias entre versiones."
        log_lines.append(message)

    return log_lines

def process_path(target_path: str):
    """Analiza un archivo individual o todos los .py, .java y .js dentro de un directorio."""
    processed_count = 0
    if os.path.isdir(target_path):
        files = []
        exts = ('.py', '.java', '.js')
        for root, _, filenames in os.walk(target_path):
            for name in filenames:
                if any(name.lower().endswith(ext) for ext in exts):
                    files.append(os.path.join(root, name))
        files.sort()
        if not files:
            print(f"No se encontraron archivos .py, .java o .js en '{target_path}'.")
            return
        for file_path in files:
            if _run_analysis(file_path):
                processed_count += 1
        print(f"Análisis ejecutado exitosamente. Archivos procesados: {processed_count}")
    else:
        if _run_analysis(target_path):
            processed_count += 1
        print(f"Análisis ejecutado exitosamente. Archivos procesados: {processed_count}")


def _run_analysis(file_path: str):
    """
    Ejecuta el análisis, muestra métricas y registra versiones para un archivo.
    """
    try:
        # Analizar el archivo actual
        analysis = analyze_file(file_path)

        version_path = _get_version_file_path(file_path)

        # Cargar versión anterior y mostrar diff
        previous_lines = load_previous_version(version_path)
        diff_log = show_diff(previous_lines, analysis['lines'], file_path)
        
        # Guardar la versión actual para futuras comparaciones
        save_current_version(version_path, analysis['lines'])

        history_path = _append_history(
            file_path,
            [
                f"Análisis del {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} para '{file_path}'",
                f"- Tiene cabezote: {'Sí' if analysis['has_header'] else 'No'}",
                f"- Número de comentarios: {analysis['comment_count']}",
                f"- Número de líneas de código: {analysis['code_lines']}",
                f"- Fecha de último cambio: {get_last_modified_date(file_path)}",
                '',
                *diff_log,
            ]
        )
        _ = history_path
        return True
    
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    process_path('samples')
