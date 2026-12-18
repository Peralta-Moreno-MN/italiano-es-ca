# Italiano desde el español y el catalán

Curso gratuito de italiano, del A1 al C2, para quien ya habla español y catalán.

Publicado: mapa estratégico y módulo 1 (A1).

## Cómo editarlo

El texto está en `contenido/`. Las páginas `.html` de la raíz se generan, así que no las edites a mano:

```
pip install markdown
python3 build.py
```

Las marcas propias (`{italiano}`, `[CA]`, `:::drill`) se explican al principio de `build.py`.
Para añadir un módulo, crea `contenido/modulo-2.md` y súmalo a `PAGINAS` en `build.py`.
