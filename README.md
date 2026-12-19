# Italiano desde el español y el catalán · Italià des del català i el castellà

Curso gratuito de italiano, del A1 al C2, para quien ya habla español y catalán. Web en castellano (raíz) y en catalán (`ca/`).

Contenido: mapa, seis módulos con ejercicios autocorregidos y prueba de nivel, manual de consulta y rutina de estudio.

## Cómo editarlo

Cada página tiene una sola fuente en `contenido/`, con las dos lenguas juntas: `⟦castellano¦català⟧`. Los `.html` se generan, así que no los edites a mano:

```
pip install markdown
python3 build.py
```

Las demás marcas (`{italiano}`, `[CA]`, `:::drill`) se explican al principio de `build.py`.

## Por qué existe

Lo preparé para aprender italiano y lo comparto por si ayuda a otros, sobre todo a quienes trabajamos en ciencia y vamos cambiando de país.

## Aviso

Puede contener errores: no es un curso oficial ni lo ha revisado todavía un hablante nativo. Se ofrece tal cual, sin garantías, y el autor no se hace responsable de su uso. Las correcciones son bienvenidas en [Issues](https://github.com/Peralta-Moreno-MN/italiano-es-ca/issues).

## Licencia

- Textos y ejercicios (`contenido/` y las páginas generadas): [CC BY-SA 4.0](LICENSE).
- Código (`build.py`, `assets/curso.js`, `assets/estilo.css`): [MIT](LICENSE-CODE).
- Tipografía Titillium Web: [SIL Open Font License](assets/titillium-OFL.txt).
