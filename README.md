# Eluart

Catálogo de obra. Portada: menús que se cruzan.

El sitio anterior quedó guardado en la rama `archivo-sitio-anterior`.

## Cómo está hecho (tres piezas)

- `index.html`: la página, con los menús y los idiomas. Casi nunca hay que tocarla.
- `obra/`: una carpeta por obra, con sus imágenes. Ejemplo: `obra/030001_MexiCo/`.
- `obra.json`: la lista de obras. Cada obra dice su carpeta, sus imágenes y en qué cajones va.

## Cómo agregar una obra, sin ayuda

1. **Sube las imágenes.** En github.com/eluart/eluart.github.io → `Add file` → `Upload files`. Arrastra las imágenes y, en el nombre, escribe la carpeta delante, por ejemplo `obra/040001_Cigar/01_master.jpg`. GitHub crea la carpeta solo. Abajo pulsa `Commit changes`.
   - Usa nombres sin espacios ni acentos: `01_vista.jpg`, `02_detalle.jpg`.
   - Para la web basta con imágenes de 1500 px de lado o menos.
2. **Edita `obra.json`.** Ábrelo → lápiz (editar). Copia un bloque `{ ... }` completo, pégalo después de una coma y cambia los datos:

```
  {
    "id": "040001",
    "titulo": "Cigar",
    "carpeta": "obra/040001_Cigar",
    "imagenes": ["01_master.jpg"],
    "ano": ["2004"],
    "color": ["orange"],
    "procedimiento": ["pintado"]
  }
```

   - Entre obra y obra va una coma: `}, {`. Después de la última obra no lleva coma.
   - Los valores se escriben **como se llaman en Figma**: `green`, `pale`, `happy`, `landscape`, `square`, `pintado`, `perdido`…
   - Categorías posibles: `color`, `cualidad`, `animo`, `motivo`, `formato`, `ano`, `procedimiento`, `destino`.
   - Una obra puede tener varios valores: `"color": ["red", "white"]`.
   - Una categoría que no sabes, simplemente no la pongas.
   - Datos de la ficha (opcionales), en la misma obra: `"rescate": "2026"` (año en que se reformateó: aparece como "reformateada en"), `"tecnica": "óleo sobre tela"`, `"medidas": "50 × 70 cm"` (siempre alto × ancho), `"imagen": "original"` (o `rescatada`, `provisional`).
   - Texto largo (opcional): `texto.es.txt`, `texto.en.txt`, `texto.fr.txt` dentro de la carpeta de la obra (o un solo `texto.txt` para todos los idiomas).
   - Técnica en otros idiomas: `"tecnica_en"`, `"tecnica_fr"`.
   - Dónde se exhibió: `"exhibicion": ["Diploma ENSBA, París, 2007"]` (aparece como "exhibida en …").
   - Edición (obra digital): `"edicion": "6"` (aparece "edición de 6"; `"1"` aparece "pieza única").
   - Serie o colección de objkt: `"serie": "Mouse Paintings Vol. 1"`. Link a objkt: `"link": "https://objkt.com/tokens/..."`.
   - Documento que acompañaba la obra (PDF, etc.): súbelo a la carpeta y agrega `"documento": "05_texto.pdf"` y, si quieres, su idioma: `"documento_idioma": "fr"`.
3. Pulsa `Commit changes`. En uno o dos minutos aparece en eluart.github.io.

Si después de guardar la página sale vacía, casi siempre es una coma de más o de menos en `obra.json`. GitHub marca el error en rojo al abrir el archivo.
