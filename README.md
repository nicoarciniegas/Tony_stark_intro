# Tony Stark Intro

Detecta un **doble aplauso** con el micrófono y dispara una entrada épica al estilo Tony Stark:

1. Reproduce *Should I Stay or Should I Go* en Spotify.
2. Abre una nueva ventana de Visual Studio Code.

## Requisitos

- Python 3.x
- Paquetes: `sounddevice`, `numpy`
- Spotify instalado
- VS Code instalado en la ruta por defecto (`%LOCALAPPDATA%\Programs\Microsoft VS Code`)

```bash
pip install sounddevice numpy
```

## Uso

**Con consola:**
```bash
python main.py
```

**Sin consola (silencioso):**
Ejecuta `iniciar.vbs` — corre el script en segundo plano sin ventana visible.

## Configuración

Edita las constantes al inicio de `main.py` para ajustar sensibilidad, tiempos de aplauso, etc. Activa `DEBUG = True` para ver los valores de RMS en consola y calibrar.

## Notas

- El script se detiene automáticamente tras ejecutar la acción o después de 30 minutos.
- El algoritmo filtra música y voces: solo detecta sonidos cortos e impulsivos (aplausos).
