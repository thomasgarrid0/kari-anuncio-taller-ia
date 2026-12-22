# Anuncio de taller · IA para negocios (Kari, Viña del Mar)

Anuncio pagado vertical de ≈28,7 s: gancho real de Kari + cuerpo con voz clonada (ElevenLabs) + CTA real, montado con código y entregado como borrador de CapCut, en rosa pastel.

| Carpeta | Contenido |
|---|---|
| `PROMPTS.md` | Pedidos al asistente, textos de voz y prompts de imágenes |
| `guiones/` | Guion v1 y v2 (v2 enfocado en «la competencia ya usa IA») |
| `montaje_ia/` | Scripts de este video: voz, color, títulos 3D, escenas, borrador CapCut, vista previa |
| `base_organico_montaje/` | Scripts del montaje anterior de los que parten los de IA |
| `dependencias/` | Plantilla y efectos de sonido que usa el borrador |
| `imagenes_chatgpt/` | Las dos láminas 3D generadas en ChatGPT |
| `skills/`, `reglas/` | Skill y documentos de reglas de edición de talleres de Kari |

**No incluido a propósito:** videos en bruto, vistas previas, audios de la voz clonada y claves. Los scripts tienen rutas de un PC con Windows y requieren ffmpeg, Python (numpy, opencv, mediapipe, faster-whisper, whisperx) y pycapcut.

Flujo: `1_preparar.py` (voz y cámara) → `1a_lut_gancho.py` (color) → `2_titulos.py` → `3_escenas.py` → `4_borrador.py` (CapCut) → `preview.py`. `voz_v2.py` rehace el gancho con la voz clonada alineada a los labios.
