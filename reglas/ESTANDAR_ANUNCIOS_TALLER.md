# Estándar · Anuncios de taller presencial (IA + material real + avatar propio)

Aprendido con «Anuncio Viña v2» (25–26/11/2026) y «Anuncio Verano v3» (26/11/2026).
**Alcance:** solo videos y anuncios de **taller presencial**. No aplicar este estilo a otros tipos de video ni agregar aquí otros estilos.
**Para empezar uno nuevo, pedir:** ciudad, público y enfoque (ejemplo: «Quilpué, para mamás, comercio electrónico»).
**Rutas:** las relativas (`anuncio_verano/…`, `anuncio_vina/…`) parten de `C:\Users\Usuario\Desktop\CLAUDE PROYECTOS\rea_videos\Thomas`.
**Referencia viva:** borrador de CapCut «Anuncio Verano v3» y `anuncio_verano/montaje/7_borrador_v3.py`.
No hay métricas de rendimiento de estos dos anuncios: el estándar recoge lo que se pidió y corrigió, no lo que vendió.

## 1. Fórmula
Base: el anuncio del taller en La Serena (el usuario informó que funciona; sin métricas). La idea: **mostrar el taller ocurriendo**, con gente real.

| Bloque | Qué va |
|---|---|
| Gancho (0–4 s) | Lista o llamado directo, con la **ciudad** dicha y en pantalla |
| Los 3 modelos | Trading · comercio electrónico · IA, una tarjeta 3D a pantalla completa cada uno |
| Problema | El dolor del momento (verano: «diciembre, enero, febrero… llega marzo y todo sigue igual») |
| Evento | «Este fin de semana» + «taller presencial» (**único golpe grande**) |
| Promesa y objeción | Sistema para monetizar habilidades · sin experiencia previa |
| Cierre (avatar) | «Soy Thomas y te espero en Viña del Mar. Haz clic acá abajo y recibe toda la información. Los cupos son limitados.» |
| Tarjeta final (≈2,7 s) | Taller presencial, ciudad, 3 temas, fecha, un solo botón |

Duración: pidió 1 min, pero terminó prefiriendo **≈33 s**. Partir en 30–38 s.

## 2. Preferencias del usuario
- **Guion antes de generar nada**: mostrarlo y esperar aprobación. Chequear siempre que diga **Viña del Mar** (o la ciudad que toque).
- Gancho **rápido, sin cadena de preguntas**. Frases cortas.
- «Este fin de semana» en vez de fecha fija, para reutilizar el anuncio.
- Visuales **exactamente según el timestamp de la voz**.
- Escenas del taller **elegidas por lo que se está diciendo**.
- Nada aburrido: las píldoras apiladas para los 3 modelos se rechazaron → **tarjetas 3D** llamativas.
- Ritmo alto: sin silencios, voz a 1,1× y luego otro 1,1× sobre todo el video (≈1,21× la narración).
- Sin subtítulos bajo los rótulos grandes; subtítulos solo donde no hay título (en Verano: solo en el avatar, ≤3 palabras).
- Montaje **editable en CapCut**, estilo plantilla de Kari.

## 3. Proceso (en orden)
1. **Guion** (skill `guionizacion-ads-formula100k`). No inventar fechas, cupos, casos ni promesas de ingresos.
2. **Voz**: ElevenLabs por el conector del usuario, voz «Thomas Garrido» (`4bzo2YQNwFQvkjXr5D2W`), modelo `eleven_v4`, flow `5cgZL6RaOZcFbBdwLgY7`. Narración de ≈35 s: 493 créditos.
   **No usar** la clave del `.env` de `videos-avatar-formula100k` (parece de otra cuenta).
3. **Avatar de cierre**: reutilizar `anuncio_vina/avatar_gemini/avatar_cierre_gemini.mp4` **mientras el texto del cierre y la ciudad no cambien** (ahorra ≈5.138 créditos). Ver §4.
4. **Pista de voz** (`1_voz.py`): quita silencios ≥0,20 s, 1,1× al cuerpo, alinea el cierre por tramos con la boca, cadena de voz, −13,8 LUFS.
5. **Tiempos**: `2_palabras.py <carpeta work>` (Python de whisperx) → corregir inicios de frase a mano con pausas y espectrograma → `3_timestamps.py` (CSV, MD, SRT, a 24 fps). Entregar la hoja.
6. **Planos** (`2_planos.py`): material de `C:\Users\Usuario\Desktop\Nueva carpeta (3)`, mirando cuadros antes de elegir. 1440×2560, 24 fps, sin audio.
7. **Imágenes**: ChatGPT en el Chrome de este PC (comprobar con `list_connected_browsers`; una vez las descargas quedaron en el Mac). Pedir permiso antes de descargar.
8. **Tarjetas 3D** (`5_objetos.py`): ver §5.
9. **Borrador CapCut** (`7_borrador_v3.py "Nombre nuevo"`): CapCut cerrado, respaldo del índice.
10. **Exportar desde CapCut, revisar y mandar previo** 720p al usuario.

Intérpretes: borrador → `~/.capcut-pro-editor/venv/Scripts/python.exe` con `PYTHONUTF8=1`; transcripción → `~/.cache/watch/whisperx-venv/Scripts/python.exe`; resto → Python 3.12 del sistema.

## 4. Avatar y voz
- **HeyGen Avatar 4** acepta audio propio (estimado 4.848 créditos). Quedó configurado, no se generó: su calidad no está comparada.
- **Gemini Omni** (en ElevenLabs) no acepta audio: genera otra voz, que se reemplaza en la edición. 8 s, 1080×1920, 5.138 créditos.
  - Foto como **primer cuadro**; orden corta, con el contexto verdadero (foto propia, invitación a su propio taller), cámara fija, manos quietas, sin música ni textos y **diálogo con tiempos en segundos** sacados de la voz clonada.
  - El primer intento lo bloqueó su filtro de seguridad; un segundo, con la orden reescrita a pedido del usuario, pasó. **Si vuelve a bloquearse, no seguir reformulando**: avisar y ofrecer HeyGen. La orden con contexto propio solo sirve si es verdad.
- Alineación: la voz clonada se parte en 4 tramos con un desfase por tramo (tabla en `1_voz.py`); quedó con ≤70 ms de desfase en la primera prueba. **Un avatar nuevo exige medir esa tabla de nuevo.**
- Avisar el costo y esperar aprobación antes de generar video.

## 5. Estilo visual
Referencias del usuario: `CLAUDE PROYECTOS\referecnias motion grafics`.
- **Ref. 1**: fondo hueso con líneas finas, objeto 3D al borde, frase armada palabra a palabra (gris chico + negro/naranjo grande).
- **Ref. 2**: degradado cálido (naranjo de verano) y píldora con la pregunta clave.
- **Ref. 3**: una palabra por pantalla, blanco ↔ negro (meses, «este fin de semana»).
- Intercalar esos fondos con planos reales: zoom «golpe», medio y abierto. Cambio de plano cada 1–2 s (0,5 s en las enumeraciones).
- Montserrat. Subtítulo Arimo 16, y −0,18.

**Tarjeta 3D por modelo** (1080×1920, ProRes 4444 con alfa):
- Objetos pedidos a ChatGPT en **una sola imagen PNG transparente**, apilados y separados; el script los recorta.
- Trading: velas + flecha dorada, verde. E-commerce: carrito con cajas y celular, naranjo. IA: robot + chip, azul.
- Velo de color sobre el taller, rayos giratorios, halo, anillo de impacto, chispas, entrada con rebote y giro, flotación.
- Encima, texto editable: número 20 (y −0,25) y nombre gigante. Una línea: 34, y −0,39. Dos líneas: y −0,372 y −0,522, tamaños 23–28.
- **Las líneas con menos separación se pisan con la sombra** (se vio solo en el video exportado).
- Textos de tarjeta: solo animación de entrada, salida por corte.

## 6. Sonido
- Voz: `highpass=f=80,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=120:makeup=5.4,alimiter=limit=0.78:attack=3:release=60:latency=1:level=0`; mezcla ≈ −13,8 LUFS.
- SFX reales (`sfx_v6`), con intención; riser + impacto grande + brillo **solo** en «taller presencial».
- Música: Verano `house-1`, Viña `corporate-1`, a −30 LUFS; baja en las frases de «marzo» y se corta 0,4 s antes del golpe.

## 7. Acelerar un montaje ya hecho
Factor K: voz con `atempo=K` (conserva el tono); tiempos de palabras, escenas, CTA y tarjeta final ÷K; el avatar consume `duración × K` de su fuente. La música no cambia de tempo. Generar archivos y borrador **con nombre nuevo**.

## 8. Antes de entregar
- [ ] Hoja de contacto del **video exportado** (no basta con CapCut), mirando cada tarjeta.
- [ ] Volumen y pico medidos.
- [ ] Transcripción de la mezcla: guion completo, sin repeticiones, ciudad reconocida.
- [ ] Decir qué no se comprobó (escuchar, reproducir de corrido, labios en movimiento).
- [ ] Previo 720p enviado con SendUserFile e indicar cuál es la copia 2K buena.
- [ ] Versiones anteriores intactas; a la papelera solo si lo pide.

Avisos que corresponde dar: planos de otras ciudades no se presentan como de Viña; confirmar fecha y cupos reales; permiso de imagen de los asistentes; la expositora de `estracto talleres Ecomerce` no es el usuario.

## 9. Para hacer un anuncio nuevo
Copiar `anuncio_verano/montaje` a una carpeta nueva y partir de **`7_borrador_v3.py`**.
- **No ejecutar `6_v3.py`**: fue el generador puntual de la v3 y sobrescribiría `7_borrador_v3.py` perdiendo dos correcciones hechas después (interlineado y salida por corte). `4_borrador.py` es la v2.
- Los scripts **no son genéricos**. Cambiar a mano: `PLANOS`; tiempos de `E` y de `3_timestamps.py`; `ESC`; textos y palabras que busca `wt()`; tiempos del CTA (`28.23`, `25.4584`, `31.65`); grupos de subtítulos; eventos de SFX; huecos de música; rutas de la voz.
- `7_borrador_v3.py` parte de `work/voz.wav` (narración ya a 1,1×) y le aplica `K = 1.1` encima.
- **Caché:** `2_planos.py` no rehace un plano que ya existe y el borrador reutiliza `work/musica_raw.wav`. Al copiar la carpeta, empezar con `work/` vacía.
- Dependen de archivos fuera de la carpeta: el avatar y la flecha en `anuncio_vina/` (rutas relativas: la carpeta nueva va dentro de `rea_videos\Thomas`), y `build_plantilla_v2.py`, `sfx_v6.py` y recursos de `Kari\Plantilla_CapCut`.

## 9 b. RECHAZADO: Thomas a cámara (Viña · Fika v1, 28/11/2026) — qué NO repetir
Carpeta `anuncio_vina_2026-11-28/`. El usuario la rechazó por completo:
- **Voz deformada a los labios** (WSOLA, `montaje/3_voz.py`): se acelera hasta 2× y luego hace pausas. No deformar la voz; la voz manda.
- **Textos detrás de la cabeza** tapados por la silueta y armados letra por letra: se leen palabras cortadas.
- **Efectos fuera de tiempo:** las animaciones letra por letra terminan 0,3–0,6 s después de la palabra.
- **Sin emoción:** sin cortes al ritmo de la música, música plana y siempre el mismo pulso.
Sí sirve: los 12 efectos propios en `rea_videos\_compartido\efectos_sonido_propios\` y escribir cada pedido a ChatGPT en una sola línea.

## 10. Fallas conocidas y su arreglo
Corregidas en «Anuncio Ingresos Extra v1» (`anuncio_ingresos_extra/montaje/4_borrador.py`). **Para un anuncio nuevo, partir de esa carpeta** (reemplaza lo dicho en §9 sobre `7_borrador_v3.py`).
- **Píldoras:** el fondo subía y el texto ya estaba puesto → ahora el fondo entra con un fundido de 0,1 s.
- **«Trading» muy corto:** numerar en el guion («Uno… Dos… Tres…») e insertar 0,12 s de pausa tras «Trading» (`_hueco` en `1_voz.py`, con el segundo medido a mano). Quedó en 0,83 s.
- **Líneas que se pisan con la sombra:** revisar todos los títulos de dos líneas en el video exportado, no solo las tarjetas. Gancho y_ 0,155/0,04 · «Taller/Presencial» 0,142/0,03.
- **Música:** el script llama a `python`, que no tiene numpy; generar antes `work/musica_raw.wav` con Python 3.12 del sistema (`biblioteca.py pista house-1 <duración+1> <ruta> 0 -30`).
- **Tiempos:** `mapa_tiempos.py` lleva los tiempos por palabra de ElevenLabs a la pista sin silencios; confirmar los límites dudosos con el espectrograma.
- Cada tarjeta empieza con un instante solo de anillo, antes de que aparezcan objeto y nombre.
- «Anuncio Verano v3»: la copia buena es `Anuncio Verano v3(1).mp4` en `Downloads\IACREATORS THOMAS`.
