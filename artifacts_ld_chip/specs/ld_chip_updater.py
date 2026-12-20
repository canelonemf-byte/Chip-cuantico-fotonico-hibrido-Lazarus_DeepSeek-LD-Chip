#!/usr/bin/env python3
"""
LD-Chip Specification Manager & Converter v2
Desarrollado para: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & DeepSeek AI Research.

Este script automatiza la actualización, validación y sincronización de las especificaciones
técnicas del LD-Chip en los tres formatos estandarizados: JSON, YAML y Markdown.
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, List

import yaml


SCHEMA_KEYS = {
    "proyecto": [
        "meta", "objetivo", "datos_clave", "tareas",
        "riesgos", "decisiones", "proximo_paso"
    ],
    "meta": ["id", "nombre", "estado", "fecha", "responsable", "tags"],
    "tarea": ["id", "tarea", "estado", "prioridad", "responsable", "fecha"]
}


def validar_estructura(spec: Dict[str, Any]) -> bool:
    """Verifica que la especificación cumpla con el esquema requerido."""
    if "proyecto" not in spec:
        raise ValueError("Error de Esquema: Falta el nodo raíz 'proyecto'.")
    
    proj = spec["proyecto"]
    for key in SCHEMA_KEYS["proyecto"]:
        if key not in proj:
            raise ValueError(f"Error de Esquema: Falta la clave '{key}' en 'proyecto'.")
            
    meta = proj["meta"]
    for key in SCHEMA_KEYS["meta"]:
        if key not in meta:
            raise ValueError(f"Error de Esquema: Falta la clave '{key}' en 'proyecto.meta'.")
            
    if not isinstance(proj["tareas"], list):
        raise ValueError("Error de Esquema: 'tareas' debe ser una lista.")
        
    for idx, t in enumerate(proj["tareas"]):
        for key in SCHEMA_KEYS["tarea"]:
            if key not in t:
                raise ValueError(f"Error de Esquema: Falta '{key}' en tarea index {idx}.")
                
    return True


def json_a_markdown(spec: Dict[str, Any]) -> str:
    """Convierte la especificación JSON a formato Markdown optimizado."""
    proj = spec["proyecto"]
    meta = proj["meta"]
    
    tags_str = ", ".join([f"`{t}`" for t in meta["tags"]])
    
    md = f"""# Especificación Técnica: {meta['nombre']}

**ID:** `{meta['id']}`  
**Estado:** {meta['estado']}  
**Fecha:** {meta['fecha']}  
**Responsable:** {meta['responsable']}  
**Tags:** {tags_str}

---

## Objetivo
{proj['objetivo']}

## Datos Clave
"""
    for d in proj["datos_clave"]:
        md += f"- {d}\n"
        
    md += "\n## Secuencia de Tareas / Manufactura\n"
    for t in proj["tareas"]:
        md += f"- **[{t['id']}] {t['tarea']}** | Estado: `{t['estado']}` | Prioridad: `{t['prioridad']}` | Responsable: {t['responsable']} | Fecha: {t['fecha']}\n"
        
    md += "\n## Riesgos Identificados\n"
    for r in proj["riesgos"]:
        md += f"- {r}\n" if r else "- Ninguno documentado\n"
        
    md += "\n## Decisiones de Diseño\n"
    for dec in proj["decisiones"]:
        md += f"- {dec}\n"
        
    md += f"\n## Próximo Paso\n{proj['proximo_paso']}\n"
    
    return md


def actualizar_y_sincronizar(
    json_path: Path,
    out_dir: Path,
    nuevos_datos_clave: List[str] = None,
    nueva_tarea: Dict[str, str] = None,
    nuevo_proximo_paso: str = None,
    version_suffix: str = "-v2"
) -> Dict[str, Path]:
    """Carga, actualiza, valida y exporta las especificaciones en JSON, YAML y Markdown."""
    
    with open(json_path, "r", encoding="utf-8") as f:
        spec = json.load(f)
        
    validar_estructura(spec)
    
    # Aplicar actualizaciones opcionales
    if nuevos_datos_clave:
        spec["proyecto"]["datos_clave"].extend(nuevos_datos_clave)
        
    if nueva_tarea:
        for k in SCHEMA_KEYS["tarea"]:
            if k not in nueva_tarea:
                nueva_tarea[k] = ""
        spec["proyecto"]["tareas"].append(nueva_tarea)
        
    if nuevo_proximo_paso:
        spec["proyecto"]["proximo_paso"] = nuevo_proximo_paso
        
    # Re-validar
    validar_estructura(spec)
    
    base_stem = json_path.stem.replace("-v1", "").replace("-v2", "")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    json_out = out_dir / f"{base_stem}{version_suffix}.json"
    yaml_out = out_dir / f"{base_stem}{version_suffix}.yaml"
    md_out = out_dir / f"{base_stem}{version_suffix}.md"
    
    # Exportar JSON
    with open(json_out, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
        
    # Exportar YAML
    with open(yaml_out, "w", encoding="utf-8") as f:
        yaml.dump(spec, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
        
    # Exportar Markdown
    md_content = json_a_markdown(spec)
    with open(md_out, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    return {"json": json_out, "yaml": yaml_out, "md": md_out}


if __name__ == "__main__":
    src_json = Path("/workspace/artifacts/ld-chip-spec.json")
    if not src_json.exists():
        src_json = Path("/workspace/scratch/ld-chip-spec.json")
        
    if not src_json.exists():
        print("Error: No se encontró el archivo base ld-chip-spec.json")
        sys.exit(1)
        
    scratch_dir = Path("/workspace/scratch")
    
    out_paths = actualizar_y_sincronizar(
        json_path=src_json,
        out_dir=scratch_dir,
        nuevo_proximo_paso="Sincronización multi-formato automatizada y validada para Inteligencia Artificial.",
        version_suffix="-v2"
    )
    
    print("Sincronización en scratch completada con éxito:")
    for fmt, p in out_paths.items():
        print(f" - {fmt.upper()}: {p}")
