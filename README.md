# Eluart

Catálogo de obra. Portada: tres menús que se cruzan (influencia, año, procedimiento).

El sitio anterior quedó guardado en la rama `archivo-sitio-anterior`.

## Cómo está hecho

- `index.html`: la página, los menús, los idiomas (ES / EN / FR) y la lógica. Casi nunca hay que tocarla.
- `noestilo.css`: casi vacío a propósito (look raw). Solo tiene lo que hace funcionar el acomodo.
- `obra/`: una carpeta por obra, con sus imágenes. Ejemplo: `obra/030001_MexiCo/`.
- `obra.json`: la lista de obras. Cada obra dice su carpeta, sus imágenes y en qué cajones va.
- `herramientas/colores.py`: propone el color de una imagen (lo usa Claude al subir obra).

## Cómo se comporta

- A la vista solo hay tres menús: influencia, año y procedimiento (`A_LA_VISTA` en `index.html`). Las demás categorías siguen en `obra.json`, en los cruces al azar y en los links. La versión con todos los menús está en la etiqueta `menus-completos-2026-12-29`.
- Sin nada elegido, la portada da un cruce al azar. Un link viejo que ya no da obras también.
- Los menús se cruzan (todos a la vez). Todas las opciones se pueden elegir: si una no cruza con lo elegido, suelta lo que estorba.
- **El cruce decide el tamaño.** Si el cruce da una sola obra, se ve a tamaño real. Si da varias, se reparten la pantalla: el alto de cada una es la raíz de (área de pantalla ÷ número de obras), mínimo 60 px. Abajo de 150 px la ficha se esconde y queda solo la imagen.
- Al elegir un color, el fondo de la página toma ese color.
- Orden: de la más nueva a la más antigua (por el id).
- Las obras con sonido suenan con el mouse encima (o al tocarlas en el teléfono), una a la vez; en la ficha dicen "(sonido)".
- La dirección guarda el cruce, así que se puede compartir: `eluart.github.io/?motivo=animal&lang=fr`.

## Cómo agregar una obra, sin ayuda

1. **Sube las imágenes.** En github.com/eluart/eluart.github.io → `Add file` → `Upload files`. Arrastra las imágenes y, en el nombre, escribe la carpeta delante, por ejemplo `obra/040001_Cigar/01.jpg`. GitHub crea la carpeta solo. Abajo pulsa `Commit changes`.
   - Nombres sin espacios ni acentos: `01.jpg`, `02.jpg`.
   - Para la web bastan 1000–1500 px de lado. Video: mp4 de unos 1000 px de ancho. GIF de más de 10 MB: mejor pasarlo a mp4.
   - Si cambias una imagen, súbela con otro nombre (`02.jpg`) para que el navegador no muestre la vieja.
2. **Edita `obra.json`.** Ábrelo → lápiz (editar). Copia un bloque `{ ... }` completo, pégalo después de una coma y cambia los datos:

```
  {
    "id": "040001",
    "titulo": "Cigar",
    "carpeta": "obra/040001_Cigar",
    "imagenes": ["01.jpg"],
    "ano": ["2004"],
    "color": ["orange"],
    "procedimiento": ["pintado"]
  }
```

   - Entre obra y obra va una coma: `}, {`. Después de la última obra no lleva coma.
   - `id`: fecha AAMMDD (y una letra si hay varias el mismo día: `250326a`). Decide el orden.
   - Una obra puede tener varios valores: `"color": ["red", "white"]`. Una categoría que no sabes, no la pongas.
3. Pulsa `Commit changes`. En uno o dos minutos aparece en eluart.github.io.

Si después de guardar la página sale vacía, casi siempre es una coma de más o de menos en `obra.json`. GitHub marca el error en rojo al abrir el archivo.

## Categorías y valores

Los valores se escriben con su clave (la primera palabra de cada lista en `index.html`).

- `color`: white, gray, black, blue, cyan, green, lemon-lime, yellow, orange, red, magenta, pink, blush
- `ano`: 2003–2010 y 2019–2026 (el hueco es a propósito)
- `procedimiento`: dibujado, pintado, recortado o pegado, construido, transferido, fotografiado, escaneado, filmado, animado, sonorizado, programado, generado, encontrado
- `formato`: horizontal, vertical, square, panoramic, irregular
- `estilo`: davidiano, gauguiniano, matissiano, picassiano, dechiriquiano, magrittiano, gustoniano, richteriano, expressionistic, popesque, cartoonesque, op, minimalistic, paint, pixeleado, glitcheado
- `cualidad`: bright, dark, pale, muted, glossy, matte, rough, smooth
- `motivo`: landscape, panorama, figure, portrait, still life, interior, genre scene, architecture, animal, abstract
- `animo`: happy, sad, calm, nervous, bored, nostalgic
- `exposicion`: no se escribe; la categoría se arma sola con las líneas de `exhibicion` de cada ficha (de la más nueva a la más vieja). Escribe cada expo siempre igual: nombre, lugar, ciudad, año.
- `destino`: sin destino, exhibido, publicado, vendido, regalado, prestado, perdido, destruido, incierto, desconocido

## Reglas del catálogo

- **Solo se sube obra minteada o exhibida.** Lo inacabado no.
- **Año:** el del minteo. Excepción: obra hecha años antes y minteada después lleva el año en que se hizo.
- **Serie:** el nombre de la colección de objkt, aunque mezcle épocas.
- **Destino:**
  - `destruido` solo si se quemó el 100 % de la edición.
  - Quema parcial con copias vivas: `publicado` (+ `vendido` si hay copia en otra wallet).
  - Copias que siguen solo en la wallet propia: `publicado`.
  - Doble minteo cuenta como una obra.
- **Medidas:** siempre alto × ancho.
- **Técnica:** corta, como cartela de museo.
- **Imagen mala no se publica.** En duda, se pregunta antes.

## Datos de la ficha (opcionales)

- `"serie": "Mouse Paintings Vol. 1"`: aparece entre paréntesis junto al título.
- `"tecnica": "óleo sobre tela"`, y en otros idiomas `"tecnica_en"`, `"tecnica_fr"`.
- `"medidas": "50 × 70 cm"`.
- `"imagen": "original"` (o `rescatada` si se sacó de una captura, `provisional` si falta la buena).
- `"edicion": "6"`: aparece "edición de 6"; `"1"` aparece "pieza única".
- `"sonido": true`: obra que suena (el mp4 debe traer audio). Revisa que el audio sea real: algunos mp4 traen pista vacía.
- `"exhibicion": ["Diploma ENSBA, París, 2007"]`: aparece "exhibida en …".
- `"link": "https://objkt.com/tokens/..."`: aparece "ver en objkt" (o el sitio que sea).
- `"rescate": "2026"`: año en que se reformateó; solo aparece si no es 2026.
- `"documento": "05_texto.pdf"` y `"documento_idioma": "fr"`: documento que acompañaba la obra.
- `"proceso": ["p1.jpg"]`: imágenes de proceso; aparecen bajo la ficha solo cuando la obra está sola.
- `"sola": ["04.jpg"]`: imágenes de la obra que solo aparecen cuando la obra está sola (por ejemplo, alguien usándola).
- Texto largo: `texto.es.txt`, `texto.en.txt`, `texto.fr.txt` dentro de la carpeta (o un solo `texto.txt`).
