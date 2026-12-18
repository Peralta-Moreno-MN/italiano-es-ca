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
