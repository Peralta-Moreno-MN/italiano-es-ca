# 👉 [Entrar en el curso](https://peralta-moreno-mn.github.io/italiano-es-ca/) · [Entra al curs](https://peralta-moreno-mn.github.io/italiano-es-ca/ca/)

**Italiano desde el español y el catalán.** Curso abierto y gratuito, del A1 al C2, para quien ya habla las dos lenguas.

**Italià des del català i el castellà.** Curs obert i gratuït, de l'A1 al C2, per a qui ja parla totes dues llengües.

[![Portada del curso: mapa de líneas del A1 al C2](docs/assets/portada.png)](https://peralta-moreno-mn.github.io/italiano-es-ca/)

Seis módulos con ejercicios que se corrigen solos y prueba de nivel, manual de consulta, rutina de estudio y curiosidades. Lo preparé para aprender italiano y lo comparto por si ayuda a otros, sobre todo a quienes trabajamos en ciencia y vamos cambiando de país.

> **Aviso.** Puede contener errores: no es un curso oficial ni lo ha revisado todavía un hablante nativo. Se ofrece tal cual, sin garantías, y no me hago responsable de su uso.

- **¿Has visto un error?** [Avísame aquí](https://github.com/Peralta-Moreno-MN/italiano-es-ca/issues).
- **Fuentes:** [qué está comprobado y qué no](REFERENCIAS.md). Para citar el curso, usa [CITATION.cff](CITATION.cff).
- **Licencia:** textos y ejercicios, [CC BY-SA 4.0](LICENSE); código, [MIT](LICENSE-CODE); tipografía Titillium Web, [SIL OFL](docs/assets/titillium-OFL.txt).

## Créditos

Idea, enfoque y decisiones: [Peralta-Moreno-MN](https://github.com/Peralta-Moreno-MN). Textos, ejercicios, diseño y código: hechos conversando con [Claude](https://claude.ai), la inteligencia artificial de Anthropic.

<details>
<summary>Cómo editar el curso</summary>

Cada página tiene una sola fuente en `contenido/`, con las dos lenguas juntas: `⟦castellano¦català⟧`. La web de `docs/` se genera, así que no edites sus `.html` a mano:

```
pip install markdown
python3 build.py
```

Las demás marcas (`{italiano}`, `[CA]`, `:::drill`) se explican al principio de `build.py`.

</details>
