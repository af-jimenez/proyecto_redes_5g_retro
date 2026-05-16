# Informe de Sistema: 5G Retro TV GUI & Web GUI

Este documento ofrece un reporte detallado sobre el funcionamiento y la arquitectura técnica del proyecto, abarcando tanto la nueva interfaz Retro desarrollada en Pygame como la interfaz Web basada en FastAPI/React. También se detalla cómo el sistema cumple estrictamente con el flujo de diseño basado en la Constitución del agente.

---

## 1. Descripción General del Proyecto

El sistema está diseñado para orquestar y monitorear un clúster **5G Standalone (Open5GS + srsRAN)** desplegado mediante contenedores Docker. Dado que los scripts de despliegue exigen privilegios del sistema (`ufw`, `sysctl`, comandos Docker) y dependen de variables de entorno críticas, se construyeron capas gráficas de control que se comunican con los contenedores.

### Parámetros Clave del Diseño (Metodología)

El desarrollo de la Interfaz Retro siguió estrictamente las pautas establecidas en los documentos de ingeniería del proyecto:

- **Constitución (`constitution.md`)**: Impuso un aislamiento total. Todo el código nuevo reside exclusivamente en el subdirectorio `retro_gui/` sin modificar ningún script `.sh` o `.yaml` de la raíz.
- **Especificaciones (`spec.md`)**: Definió la división del panel (60% monitor CRT interactivo, 40% panel de control) y los estados (ON/OFF) con retroalimentación visual estricta (logs tipo máquina de escribir y grafo de red).
- **Plan Arquitectónico (`plan.md`)**: Trazó la estrategia de concurrencia. La interfaz gráfica se ejecuta en el hilo principal (`main loop`), mientras que la gestión pesada de contenedores corre en hilos paralelos (`threading`) sincronizando su estado mediante colas (`queue`).
- **Tareas (`tasks.md`)**: Dividió la ejecución en pasos atómicos (desde el *scaffolding* visual, seguido por los *shaders* del tubo de rayos catódicos, el mapeo topológico y, finalmente, la API de suscriptores).

---

## 2. Componentes e Implementación (¿Qué hace cada archivo?)

### A. Entorno Retro (La Nueva Interfaz "Antigua")
Ubicada en `retro_gui/`. Se desarrolló para ofrecer una experiencia inmersiva basada en los años 80, comunicándose con un núcleo 5G del siglo XXI.

- **`main.py`**: Es el orquestador gráfico. Levanta la ventana de Pygame, lee los eventos (clics, teclas) e inicializa y alterna entre las diferentes vistas.
- **`crt_effects.py`**: Un módulo puramente gráfico encargado del efecto *Retro*. Genera líneas de escaneo (scanlines) y parpadeos aleatorios (flicker) para simular inestabilidad eléctrica sobre la matriz de píxeles.
- **`docker_control.py`**: Contiene la lógica pesada del clúster. Usando `subprocess` y `threading`, ejecuta secuencias de despliegue (ej. `sa-deploy.yaml` e `installation.sh`). Pasa los `logs` de `stdout` a la GUI en tiempo real.
- **`network_graph.py`**: Utilizando `networkx`, dibuja un mapa topológico de los componentes 5G activos (UE, AMF, UPF, gNB, etc.) y los enlaza lógicamente según la especificación 3GPP cuando el clúster está encendido.
- **`ui_components.py`**: Declara las zonas interactivas de la pantalla. Dibuja la "Terminal Verde" y el panel de botones derecho interactivo.
- **`subscriber_api.py`**: Implementa las llamadas a la Base de Datos. Dado el reciente cambio (donde descubrimos bugs en la Web GUI), este componente implementa **fallbacks robustos** ejecutando scripts (`open5gs-dbctl`) a través de `docker exec` directamente dentro de los contenedores (`webui`/`mongo`), resolviendo problemas persistentes de TTY y credenciales.

### B. Entorno Web (La Interfaz Moderna)
Ubicada en `web_gui/`. Es la interfaz previamente desplegada, diseñada para navegador y dividida en cliente-servidor.

- **`backend/main.py` & `backend/docker_control.py`**: Exponen endpoints REST (`FastAPI`) para interactuar con Docker desde el navegador y recoger su estado/logs.
- **`backend/subscriber_api.py`**: Gestiona las altas/bajas de IMSI.
- **`frontend/src/App.jsx`**: Dibuja la aplicación en React, gestionando los estados (hooks) para actualizar la tabla de suscriptores y el estatus de los contenedores mediante peticiones asíncronas.

### C. Resolución de Errores y Parches Críticos (Estabilización Web GUI)
Durante las pruebas de integración, la interfaz de navegador presentó dos fallas graves de ejecución de fondo, las cuales fueron corregidas a nivel del sistema operativo:

1. **Parche de Concurrencia en `start_web_gui.sh`:** 
   El servidor FastAPI requiere permisos elevados (`sudo`) para operar la red. Originalmente, el script lanzaba este proceso en segundo plano (`sudo uvicorn &`). Sin embargo, al no tener una terminal activa en primer plano para solicitar la contraseña, el proceso colapsaba silenciosamente y bloqueaba toda la interfaz web.
   * **Solución:** Se implementó una pre-validación de credenciales (`sudo -v`) al inicio del script. Esto obliga a la consola a cachear los permisos en primer plano antes de enviar los servidores al fondo, permitiendo un arranque fluido y sin bloqueos.

2. **Parche de Pseudo-TTY en `installation.sh`:**
   Al presionar el botón "Power" en la Web GUI, el backend intentaba ejecutar el script raíz `installation.sh` para aprovisionar a los suscriptores. Este script estaba diseñado para usar el comando `docker exec -it` (Interactive TTY). Al ejecutarse como un proceso *daemon* o sin cabeza (headless) desde la API, Docker se negaba a procesarlo, dejando la base de datos vacía de manera oculta.
   * **Solución:** Se purgaron todos los marcadores pseudo-terminales (`-t`) de los comandos `docker exec -it` dentro de `installation.sh`, forzando a usar comandos puros `exec -i`. Esto garantizó que el aprovisionamiento pueda ejecutarse tanto en ventanas locales (Retro GUI) como desde subprocesos remotos en el fondo (Web GUI).

---

## 3. Guía de Uso Rápido (Comandos e Interfaz)

El proyecto ofrece dos métodos para controlar la red, cada uno con comandos distintos debido a cómo gestionan los privilegios y las dependencias.

> [!IMPORTANT]
> Ambos sistemas están diseñados para correr desde la raíz y acceder a `venv`. Nunca arranques ambos controladores en simultáneo ya que competirían por el control del mismo Daemon de Docker.

### 📺 Opción A: Iniciar la Retro TV GUI (La nueva interfaz)
Esta interfaz es interactiva e inmersiva. Requiere permisos `sudo` para eludir prompts de contraseña al operar Docker y las tablas IP.

1. Posiciónate en la carpeta del GUI:
   ```bash
   cd /home/andres/docker_open5gs/retro_gui
   ```
2. Carga el entorno Python:
   ```bash
   source ../venv/bin/activate
   ```
3. Lanza el ejecutable manteniendo el PATH del venv:
   ```bash
   sudo env "PATH=$PATH" python main.py
   ```
   **Uso:** En la pantalla, presiona `ON/OFF` para iniciar la red. La pantalla "imprimirá" el log del despliegue en tiempo real. Una vez cargado, puedes usar el botón `TOGGLE VIEW` para ver el grafo o los botones inferiores para agregar `IMSI`.

### 🌐 Opción B: Iniciar la Web GUI (La interfaz de navegador)
Esta interfaz es ideal para control remoto y usa un script automatizado que levanta tanto el Backend (puerto 8000) como el Frontend (puerto 5173).

1. Ve a la raíz del proyecto:
   ```bash
   cd /home/andres/docker_open5gs
   ```
2. Ejecuta su lanzador universal:
   ```bash
   ./start_web_gui.sh
   ```
   *(El script te pedirá sudo internamente para instalar dependencias y levantar el servidor backend de manera elevada).*
3. **Uso:** Abre tu navegador web en `http://localhost:5173`. Tendrás acceso a una tabla moderna para listar usuarios (corregida para leer directo desde MongoDB en tiempo real) y subir nuevos suscriptores de manera estable. Para apagar todo de golpe, presiona `Ctrl+C` en esa misma terminal.
