# Plantilla de reel Tremdora: formato híbrido (gatos + gráficos)

Formato aprobado el 29/11/2026 con el reel "La edad real de tu gato".
Úsalo como base para los próximos reels de @tremdora_pets.

## 1. Material que se necesita

| Qué | Quién lo aporta | Notas |
|---|---|---|
| Guion | Se escribe juntos | Estructura de abajo; 1:10–1:15 como máximo |
| Narración | Vicky, en **ElevenLabs** con su voz | Es la voz del reel; **no se generan voces con créditos** y **nunca se acelera** |
| Clips e imágenes | Vicky, desde **Pinterest** (autorizadas) | Verticales siempre que se pueda; una imagen por idea |
| Música | Desde la biblioteca de Instagram | Se exporta el vídeo **sin música** y se añade en la app |

## 2. Estructura del guion

1. **Gancho (0–5 s):** un dato que rompe un mito o una pregunta directa ("¿Tu gato acaba de cumplir un año?").
2. **Explicación con datos:** aquí van los **gráficos**.
3. **Problema y solución útil:** algo que se pueda comprobar en casa (señales, cuándo actuar, qué hacer).
4. **Momento emotivo:** un gato real con el que conectar (por ejemplo, un gato mayor).
5. **Llamada a la acción, una sola:** *"Comenta **MUESTRA** y te envío gratis una muestra."*
   - Es una muestra gratis **solo del eBook Edad Dorada**, sin las Cartas de conexión.
   - Es un **eBook**, nunca "guía".

## 3. Estilo visual

- **Tono de marca: calma.** Nada de zooms bruscos, solo acercamientos lentos. Voz a su ritmo natural, con pausas de hasta medio segundo.
- **Mezcla:** entre **2 y 3 gráficos** por reel; el resto, gatos reales. Cada imagen tiene que corresponder con lo que dice la voz en ese momento, y no se repite ninguna.
- **Planos:** un cambio cada 2–4 s; los gráficos pueden durar 5–10 s porque se animan.
- **Sin títulos grandes encima de las fotos.** La única excepción es el cierre: "Comenta MUESTRA ↓ · muestra gratis del eBook Edad Dorada", pequeño y arriba.

### Gráficos (`graficos.py`)
- Fondo crema `#FBF4E8`, texto marrón `#3A2A1F`, dorado `#D49A2A`, rojo suave `#C9573F` (para lo "incorrecto").
- Tipografía Inter (Black / ExtraBold / SemiBold), con huellitas como icono.
- Se animan siguiendo la narración: cada elemento aparece cuando la voz lo dice.
- Tipos ya hechos: **curva** (comparar dos reglas), **línea de tiempo** (cuándo hacer algo) y **tabla** con números que suben contando.
- Contenido siempre por encima del 75 % inferior de la pantalla, que queda libre para los subtítulos.

### Subtítulos
- Abajo, por encima de los botones de la app; 3–5 palabras por línea; Inter ExtraBold, tamaño 88.
- **Sobre fotos:** blancos con contorno negro, datos clave en **amarillo**.
- **Sobre gráficos:** marrón oscuro sin contorno, datos clave en **dorado**.

## 4. Audio

- Voz normalizada a −15 LUFS.
- Se entregan dos versiones:
  - **sin música**, para añadir la música en Instagram con la voz al 100 % y la música al 10–15 %;
  - **con música** propia (`musica_cumpleanos.py` o similar), unos 10 dB por debajo de la voz, de reserva.

## 5. Publicación

- Descripción: pregunta + "Comenta MUESTRA y te envío gratis una muestra del eBook Edad Dorada 🎁".
- El mismo mensaje como comentario fijado.
- Portada: la imagen más emotiva.
- ManyChat con la palabra **MUESTRA** y sus variantes ("muestra", "Muestra", "muesta").

## 6. Scripts

- `montar_reel.py`: montaje completo con `--segs`, `--ass`, `--final` y `--final --nomusic`.
  - Rutas, guion (`CH`), frases (`GROUPS`), pausas (`KNOWN_ENDS`), planos (`SEG`) y palabras resaltadas (`HL`) están al principio del archivo; se cambian para cada reel nuevo.
- `graficos.py`: generador de los gráficos animados.
- `ejemplo-edad-gatos/`: subtítulos y tiempos del primer reel, como referencia.
