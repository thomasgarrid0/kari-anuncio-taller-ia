# Edición de videos de taller · Kari

## 0. Cuándo usar este documento
**Solo** cuando el usuario pida **edición de videos de taller de Kari** (por ejemplo: «edición para videos de taller Kari», «edita el taller de Kari»).
No se aplica a videos de Kari con productos FWP, a los anuncios de taller de Thomas ni a otros videos.

## 1. Primer paso obligatorio: preguntar
**Antes de editar nada**, preguntar:

> **¿Qué tipo de video vamos a editar?**

- Hacer **solo esa pregunta** y **esperar la respuesta**.
- Antes de la respuesta no se transcribe, corta, genera, descarga ni se abre o modifica CapCut.
- Preguntar aunque el mensaje del usuario ya parezca decir el tipo (en ese caso, pedir que lo confirme).
- Se pregunta en cada video nuevo. No asumir el tipo del video anterior.
- Se pueden ofrecer ejemplos como opciones, dejando siempre abierta otra respuesta: anuncio pagado del taller · video orgánico (por ejemplo, «comenta TALLER») · unir gancho + cuerpo + cierre · promoción de temporada.

Con la respuesta, confirmar en una sola ronda solo lo que falte:
1. Qué archivos se usan y en qué orden (gancho, cuerpo, cierre).
2. Ciudad y fecha del taller.
3. Duración y formato.
4. Videos de referencia del estilo, si los hay.

Luego mostrar el **plan de edición** y esperar aprobación antes de montar.

## 2. Material en bruto
| Carpeta | Contenido (por nombre de archivo; no se ha revisado el video) |
|---|---|
| `Brutos\talleres viña\` | Tomas, ganchos y cierres del taller de Viña, y dos clips «black navidad» (4K) |
| `Brutos\talleres_100k\` | Ganchos y cierres del evento de Santiago y comentarios |
| `Referencias\` | Videos de referencia de estilo ya guardados |

- Listar la carpeta cada vez: puede haber archivos nuevos.
- Los originales de `Brutos\` no se modifican ni se mueven.
- No mezclar tomas o ciudades de talleres distintos sin preguntar.

## 3. Reglas fijas
- Responder en español.
- **Sacar siempre 1 sola propuesta** (una toma de voz, una versión, una imagen por idea); en ElevenLabs, `generations_count: 1`. No entregar alternativas para elegir. (Pedido el 2026-11-28.)
- Respetar las ediciones manuales: si el usuario ya editó el borrador, cerrar CapCut, respaldar y cambiar **solo** lo pedido. No regenerar desde el script.
- «Solo haz esa modificación»: no tocar nada más.
- Nunca sobrescribir un borrador: usar nombre nuevo. Versiones antiguas: a la papelera solo si lo pide.
- Trabajar en una carpeta nueva por video.
- No inventar fechas, precios, cupos, testimonios ni promesas de resultados.
- Pedir permiso antes de descargar archivos y avisar el costo antes de generar voz, imagen o video.
- **Voz:** ElevenLabs está conectado como plugin en Claude Code; usar siempre ese conector y generar el MP3 directamente (no pedir que suba audios ni depender de Chrome). Como el conector no sube archivos locales: TTS `eleven_v4` con «Voz Kari» (`ijIJyg3rog157e0sdLqi`) desde el guion aprobado y alinear después los tiempos a sus labios. (Pedido el 2026-11-28.)
- Nivel de calidad alto: sin efectos baratos, cortes dinámicos, cámara que sigue la cara.

## 4. Base técnica (de lo aprendido editando a Kari)
Es el punto de partida; el tipo de video y las referencias pueden cambiarla.
- **Ritmo:** sin silencios ni respiraciones; quitar frases repetidas y arranques en falso. Si repite una frase, usar la última toma completa. 1,1× aplicado en el corte, conservando el tono.
- **Planos:** abierto 1,0–1,07 · medio 1,24 · primer plano 1,42, centrados en la cara; mínimo 0,6 s; no repetir encuadre seguido.
- **Subtítulos:** 3 palabras como máximo, legibles y editables en CapCut.
- **Texto:** en el video exportado, comprobar que las líneas y sombras no se pisen y que fondo y texto entren juntos.
- **Sonido:** voz en pista aparte con `highpass=f=80,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=120:makeup=5.4,alimiter=limit=0.78:attack=3:release=60:latency=1:level=0`; mezcla ≈ −13,8 LUFS; música ≈ −30 LUFS; efectos reales, pocos y un solo golpe grande.
- **CapCut:** cerrado antes de escribir; respaldar borrador e índice; al parchear, escribir también `.bak`, `template-2.tmp` y `Timelines\<id>\`.
- **Python:** borradores con `~/.capcut-pro-editor/venv/Scripts/python.exe` y `PYTHONUTF8=1`.
- Detalle y scripts de referencia: `..\_compartido\tutoriales_capcut\texto_negativo\ESTANDAR_KARI_FWP.md` (usar solo la técnica; sus piezas de producto FWP no aplican al taller).

## 5. Entrega
- Montaje editable en CapCut + exportación.
- Revisar cuadros del video exportado, medir volumen y transcribir la mezcla.
- Enviar previo y decir qué no se pudo comprobar.

## 6. Aprendizajes por tipo de video
Todavía **no hay ningún video de taller de Kari aprobado**. Cuando se apruebe uno, anotar aquí su tipo, estilo, correcciones pedidas y el borrador de referencia.
