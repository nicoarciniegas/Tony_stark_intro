import sounddevice as sd
import numpy as np
import time
import subprocess
import webbrowser
from collections import deque

# ─── CONFIGURACIÓN ────────────────────────────────────────────────────────────
SAMPLE_RATE       = 44100   # Hz
BLOCK_SIZE        = 1024    # ~23ms por bloque
SENSITIVITY       = 4.0     # El aplauso debe ser N veces más fuerte que el ruido de fondo
THRESHOLD_MIN     = 0.12   # Umbral mínimo absoluto (ignora silencio casi total)
MAX_CLAP_DURATION = 0.25    # Segundos máximos que puede durar un aplauso (filtra música/voces)
NOISE_WINDOW      = 150     # Bloques para calcular el ruido de fondo (~3.5 segundos)
MAX_GAP               = 1.5   # Segundos máximos entre dos aplausos
MIN_GAP               = 0.15  # Segundos mínimos entre aplausos
COOLDOWN              = 2.0   # Pausa tras ejecutar la acción
INTER_SILENCE_MAX     = 0.03  # Entre los dos aplausos el RMS debe bajar de este valor
REQUIRED_QUIET_BLOCKS = 3     # Bloques consecutivos de silencio absoluto requeridos (~70ms)
MAX_RUNTIME           = 30 * 60  # Segundos máximos de ejecución (30 minutos)
DEBUG                 = False # Pon True para ver valores en consola y calibrar
# ──────────────────────────────────────────────────────────────────────────────

last_clap_time   = 0.0
last_action_time = 0.0
loud_start       = None         # Momento en que comenzó el evento ruidoso actual
noise_buffer     = deque(maxlen=NOISE_WINDOW)  # Historial de RMS para el baseline adaptativo
quiet_blocks     = 0            # Bloques consecutivos en near-silence absoluto
should_stop      = False        # Flag para detener el stream desde el callback


def on_double_clap():
    """Se ejecuta al detectar dos aplausos."""
    global should_stop

    # 1) Abrir Spotify y reproducir "Should I Stay or Should I Go" de The Clash
    # webbrowser.open("spotify:track:08mG3Y1vljYA6bvDt4Wqkj")  # Back in Black - AC/DC
    webbrowser.open("spotify:track:39shmbIHICJ2Wxnk1fPSdz")  # Should I Stay or Should I Go - The Clash

    # 2) Abrir una nueva ventana de Visual Studio Code
    import os
    vscode_path = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe")
    subprocess.Popen([vscode_path, "-n"])

    should_stop = True  # Señal para cerrar el script tras ejecutar la acción


def audio_callback(indata, frames, time_info, status):
    global last_clap_time, last_action_time, loud_start, quiet_blocks

    if status:
        print(f"[AVISO de audio]: {status}")

    rms = float(np.sqrt(np.mean(indata ** 2)))
    now = time.time()

    noise_buffer.append(rms)
    noise_floor = float(np.percentile(noise_buffer, 75)) if len(noise_buffer) > 10 else THRESHOLD_MIN
    dynamic_threshold = max(THRESHOLD_MIN, noise_floor * SENSITIVITY)

    if DEBUG:
        print(f"  RMS={rms:.4f}  baseline={noise_floor:.4f}  umbral={dynamic_threshold:.4f}  quiet_blocks={quiet_blocks}")

    if rms > dynamic_threshold:
        # ── Evento ruidoso ──────────────────────────────────────────────────
        if loud_start is None:
            # Solo iniciar un nuevo evento si hubo silencio absoluto previo.
            # Esto descarta beats de música: entre beats siempre hay señal residual.
            if quiet_blocks >= REQUIRED_QUIET_BLOCKS:
                loud_start = now
            else:
                if DEBUG:
                    print(f"  [ignorado] no hubo silencio previo suficiente (quiet_blocks={quiet_blocks})")
                return

        quiet_blocks = 0  # ya no estamos en silencio
        event_duration = now - loud_start

        if event_duration > MAX_CLAP_DURATION:
            # Dura demasiado → música, voz u otro ruido sostenido
            if DEBUG:
                print(f"  [ignorado] evento sostenido ({event_duration:.2f}s)")
        else:
            gap = now - last_clap_time
            if gap > MIN_GAP:
                if gap < MAX_GAP and (now - last_action_time) > COOLDOWN:
                    last_action_time = now
                    on_double_clap()
                last_clap_time = now
                if DEBUG:
                    print(f"  Aplauso detectado (RMS={rms:.3f}, umbral={dynamic_threshold:.3f})")
    else:
        # ── Silencio ────────────────────────────────────────────────────────
        loud_start = None
        if rms < INTER_SILENCE_MAX:
            quiet_blocks += 1
        else:
            # Ruido de fondo moderado (música jugando suave, etc.) → resetear
            quiet_blocks = 0


def main():
    start_time = time.time()

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        channels=1,
        dtype="float32",
        callback=audio_callback,
    ):
        while True:
            time.sleep(0.1)

            if should_stop:
                break

            if time.time() - start_time >= MAX_RUNTIME:
                break


if __name__ == "__main__":
    main()
