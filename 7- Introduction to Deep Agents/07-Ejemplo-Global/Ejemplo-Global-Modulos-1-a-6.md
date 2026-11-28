# 🌍 Ejemplo global · Módulos 1 a 6 — «Analista jefe de ventas de Chinook: del prototipo al despliegue»

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, la skill, el archivo de memoria y los mensajes de salida de este documento y de su ejemplo están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, subagentes y archivos (`create_deep_agent`, `read_sql`, `consultor-sql`, `AGENTS.md`, `make_graph`…) se mantienen como identificadores técnicos. Excepciones inevitables: las tablas de `Chinook.db` y la salida de la CLI `mda`, en inglés.

> 📁 **Dónde ejecutar:** el ejemplo (`Ejemplo-Global-Modulos-1-a-6.py`) funciona **lanzado desde cualquier carpeta**. Guía de preparación: [`../00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> Un único programa que reúne las ideas clave de **los seis módulos** de *Introduction to Deep Agents*.
> Archivo de código: [`Ejemplo-Global-Modulos-1-a-6.py`](Ejemplo-Global-Modulos-1-a-6.py) (comentado, con docstrings y un índice de consulta en la cabecera).
> Documentos de estudio: [M1](../01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md) · [M2](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md) · [M3](../03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md) · [M4](../04-Modulo-4-Subagentes/04-Modulo-4-Subagentes-ESTUDIO.md) · [M5](../05-Modulo-5-Proyecto-Final-Asistente-de-Ventas/05-Modulo-5-Proyecto-Final-Asistente-de-Ventas-ESTUDIO.md) · [M6](../06-Modulo-6-Managed-Deep-Agents/06-Modulo-6-Managed-Deep-Agents-ESTUDIO.md)
> **Origen:** este programa es **nuestro**, no del curso: combina las piezas de cada módulo en una aplicación nueva y más pequeña que el proyecto final del Módulo 5. Todo lo que hace cada pieza está explicado en la guía de su módulo.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📘 dato comprobado ejecutándolo

> ⚠️ **Qué se ha probado y qué no.** Las tres demos se han ejecutado de principio a fin con un **modelo simulado** (guion fijo de llamadas a herramientas): eso demuestra que las piezas están bien cableadas (subagentes, intérprete, permisos, pausa y reanudación, servidor, SDK, `mda build`), **no** que un modelo real tome las mismas decisiones. **No se ha ejecutado con claves reales**, ni se ha desplegado nada en LangSmith.

---

## 1. Qué hace el programa

Un **analista jefe de ventas** al que le pides: *«Prepara el informe de ventas de 2012 por país… y envíalo por correo»*.

1. **Planifica** con la lista de tareas (`write_todos`) y carga la **skill** `informe-ventas` y las reglas de la casa (`AGENTS.md`).
2. **Delega** la consulta SQL en el subagente `consultor-sql` (la tool `read_sql` solo la tiene él: el contexto del principal no se llena de filas).
3. **Calcula** los porcentajes con el intérprete (`eval`), no de cabeza.
4. Hace **revisar** el informe al subagente `auditor` (modelo más capaz, sin tools).
5. **Guarda** el informe en `/informes/`: es la única zona donde tiene permiso de escritura.
6. Para **enviarlo por correo** (`enviar_correo`) el grafo **se detiene** y te pide aprobar, editar o rechazar.
7. En un **hilo nuevo** recuerda las reglas de la casa (por ejemplo, la firma de los correos).
8. El mismo agente se puede **servir por HTTP** (`langgraph dev`) y **empaquetar como proyecto MDA** reutilizando los mismos textos y la misma tool.

```text
                      ┌────────────────── analista jefe (modelo fuerte, M1) ──────────────────┐
 Usuario ──► PETICIÓN │ prompt + AGENTS.md (memoria, M3) + skill informe-ventas (M3)          │
   ▲                  │ write_todos (M4)   eval: intérprete (M2)   enviar_correo ⏸ (M1)       │
   │ aprobar /        │ tools MCP: calcular_iva (M1, stdio)                                    │
   │ editar /         └───────┬───────────────────┬───────────────────────────┬───────────────┘
   │ rechazar                 │ task              │ task                      │ write_file
   │                  ┌───────▼──────┐    ┌───────▼──────┐          ┌─────────▼─────────────┐
   │                  │ consultor-sql│    │   auditor    │          │ FilesystemBackend (M2)│
   │                  │ read_sql (M1)│    │ (sin tools)  │          │ permisos: escribir    │
   │                  │ modelo barato│    │ modelo fuerte│          │ SOLO en /informes/**  │
   │                  └──────────────┘    └──────────────┘          └───────────────────────┘
   │
   └── Mismo proceso (ainvoke + MemorySaver)  ──o──  langgraph dev + SDK (M5, make_graph)  ──o──  proyecto MDA (M6, mda build)
```

---

## 2. Mapa: cada pieza → dónde se explicó en el curso

| En el `.py` | Qué es | Módulo / Lección | Símbolo |
|---|---|---|---|
| `crear_modelo`, `MODELO`, `MODELO_FUERTE` | Modelo configurable «proveedor:modelo»; barato para subagentes, fuerte para coordinar | M1 · L3 | `crear_modelo` |
| `PROMPT_PRINCIPAL` | System prompt de dominio | M1 · L4 | `PROMPT_BASE`, `PROMPT_PRINCIPAL` |
| `read_sql`, `_enviar_correo` | Tools propias (SQL de solo lectura; correo simulado) | M1 · L5 | `read_sql`, `enviar_correo` |
| `ejecutar_servidor_mcp` | Servidor MCP por stdio lanzado desde el mismo archivo | M1 · L6 | `--servidor-mcp`, `descubrir_herramientas_mcp` |
| `hilo_nuevo`, `MemorySaver` | Hilos y *checkpointer* | M1 · L7 | `hilo_nuevo`, `crear_agente` |
| `interrupt_on`, `ejecutar_con_aprobaciones` | Aprobar / editar / rechazar antes de una acción | M1 · L8 | `decisiones_para`, `ejecutar_con_aprobaciones` |
| `FilesystemBackend` + `PERMISOS_PRINCIPAL` | Backend de archivos y permisos por rutas | M2 · L2 | `crear_agente` |
| `CodeInterpreterMiddleware` | Intérprete QuickJS (`eval`) | M2 · L4 | `crear_agente` |
| `skills=["/skills"]`, `SKILL_INFORME_MD` | Skills con divulgación progresiva | M3 · L2 | `crear_proyecto` |
| `memory=["/AGENTS.md"]`, `AGENTS_MD` | Memoria del agente cargada en el prompt | M3 · L3 | `crear_proyecto` |
| `construir_subagentes` | Subagentes `consultor-sql` y `auditor`; aislamiento de contexto; `write_todos` | M4 · L1–L2 | `construir_subagentes` |
| `escribir_langgraph_json`, `make_graph` | `langgraph.json` y fábrica asíncrona | M5 · L2–L3 | `make_graph` |
| `servidor_langgraph`, `llamar_servidor` | `langgraph dev` como proceso y cliente del SDK; aprobaciones por HTTP | M5 · L2–L3 | `demo_servidor` |
| `crear_proyecto_mda`, `demo_mda` | Proyecto `define_deep_agent` + `mda build` | M6 · L1–L2 | `demo_mda` |

---

## 3. Explicación por bloques (con el código clave)

### 3.1 Un agente, sus tools y su modelo (M1)

🎓 La tool `read_sql` abre la base **en solo lectura** (`mode=ro`): es una salvaguarda más fuerte que cualquier frase del prompt. Devuelve el error como texto para que el agente corrija su SQL.

💻
```python
def read_sql(query: str) -> str:
    """Ejecuta una consulta SELECT de solo lectura sobre la base de datos Chinook (tienda de música).

    Args:
        query: Consulta SQL (solo SELECT o WITH). Cualquier otra sentencia se rechaza.

    Returns:
        Las filas devueltas (máximo 50) o un mensaje de error para que el agente corrija el SQL.
    """
    ruta = buscar_chinook()
    if ruta is None:
        return "Error: no se encuentra la base de datos Chinook.db."
    sentencia = query.strip().lower()
    if not sentencia.startswith(("select", "with")):
        return "Error: solo se permiten consultas de lectura (SELECT)."
    try:
        # mode=ro abre la base de datos en SOLO LECTURA: una salvaguarda más allá del prompt.
        with sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True) as conexion:
            filas = conexion.execute(query).fetchmany(50)
        return str(filas)
    except Exception as error:  # el agente lee el error y reintenta (M1 · Lección 5)
        return f"Error: {error}"
```

🎓 La tool de correo **simula** el envío. Se define como función normal y se envuelve aparte (`enviar_correo = tool(_enviar_correo)`) para poder copiar su **código** al proyecto MDA (3.7): una sola fuente, dos destinos.

### 3.2 Entorno seguro: backend, permisos e intérprete (M2)

🎓 El agente trabaja sobre una carpeta del proyecto (`FilesystemBackend(root_dir=…, virtual_mode=True)` limita las rutas a ella). Las reglas de permisos se evalúan **en orden y gana la primera que coincide**: se permite leer y escribir en `/informes/**` y se **deniega escribir en todo lo demás**; así el agente no puede tocar `AGENTS.md` ni `skills/`.

💻
```python
PERMISOS_PRINCIPAL = [
    FilesystemPermission(operations=["read", "write"], paths=["/informes/**"], mode="allow"),
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]
```

📘 **Comprobado:** con un modelo simulado que intenta `write_file` sobre `/AGENTS.md`, el resultado es `Error: permission denied for write on /AGENTS.md` y el archivo queda intacto; el mismo agente escribe sin problema en `/informes/ventas-2012.md`.

### 3.3 Contexto: skills y memoria (M3)

🎓 `skills=["/skills"]` expone la skill por su nombre y descripción; el cuerpo se carga **bajo demanda**. `memory=["/AGENTS.md"]` mete las reglas de la casa en el prompt de **cada** turno, también en un hilo nuevo. `crear_proyecto` escribe ambos archivos:

💻
```python
def crear_proyecto(carpeta: Path) -> Path:
    """§M3 · Crea el proyecto: ``AGENTS.md`` (memoria), ``skills/`` y ``informes/`` (única zona escribible).

    Args:
        carpeta: Carpeta del proyecto (se crea si no existe).

    Returns:
        La misma carpeta.
    """
    (carpeta / "skills" / "informe-ventas").mkdir(parents=True, exist_ok=True)
    (carpeta / "informes").mkdir(exist_ok=True)
    (carpeta / "AGENTS.md").write_text(AGENTS_MD, encoding="utf-8")
    (carpeta / "skills" / "informe-ventas" / "SKILL.md").write_text(SKILL_INFORME_MD, encoding="utf-8")
    escribir_langgraph_json(carpeta)
    return carpeta
```

📘 **Comprobado:** en el hilo nuevo, la respuesta a *«¿Cómo debo firmar los correos?»* sale del contenido de `AGENTS.md` presente en el *system prompt* (con el modelo simulado, que lo lee de ahí). La sumarización y el *offloading* de resultados grandes son automáticos en `deepagents` (Módulo 3, Lección 1) y no se configuran aquí.

### 3.4 El equipo: dos subagentes (M4)

🎓 `consultor-sql` tiene la tool `read_sql` y un modelo barato; `auditor` no tiene tools y usa el modelo fuerte. Cada uno corre con su **contexto aislado**: el principal solo recibe el texto final de cada `task`. Recuerda que `tools`, `model` y `permissions` de un subagente **reemplazan** lo heredado.

💻
```python
def construir_subagentes(modelo: Any, fuerte: Any) -> List[Dict[str, Any]]:
    """§M4 · Construye los dos subagentes (diccionarios ``SubAgent``).

    Args:
        modelo: Modelo barato para el consultor SQL.
        fuerte: Modelo capaz para el auditor.

    Returns:
        Lista para ``create_deep_agent(subagents=...)``.
    """
    return [
        {
            "name": "consultor-sql",
            "description": "Consulta la base de datos Chinook (clientes, facturas, canciones) y devuelve cifras.",
            "system_prompt": PROMPT_CONSULTOR,
            "tools": [read_sql],  # la tool vive SOLO aquí: el contexto del principal no se llena de filas
            "model": modelo,
        },
        {
            "name": "auditor",
            "description": "Revisa un informe ya redactado: totales, porcentajes y datos inventados.",
            "system_prompt": PROMPT_AUDITOR,
            "model": fuerte,
        },
    ]
```

### 3.5 El agente completo (M1 + M2 + M3 + M4)

🎓 Aquí se cablea todo. Cada argumento lleva el módulo del que viene:

💻
```python
def crear_agente(raiz: Path, herramientas_mcp: List[Any], con_checkpointer: bool = False) -> Any:
    """Ensambla el analista jefe con TODAS las piezas del curso.

    Args:
        raiz: Carpeta del proyecto (``AGENTS.md``, ``skills/``, ``informes/``).
        herramientas_mcp: Herramientas descubiertas por ``descubrir_herramientas_mcp``.
        con_checkpointer: ``True`` para ejecutarlo en el mismo proceso (con ``langgraph dev`` el servidor
            aporta la persistencia y NO se debe pasar un checkpointer propio).

    Returns:
        Grafo compilado del agente.
    """
    modelo, fuerte = crear_modelo(MODELO), crear_modelo(MODELO_FUERTE)
    agente = create_deep_agent(
        model=fuerte,                                                     # §M1 · modelo y prompt
        system_prompt=PROMPT_PRINCIPAL,
        tools=[enviar_correo] + list(herramientas_mcp),                   # §M1 · tool propia + MCP
        subagents=construir_subagentes(modelo, fuerte),                   # §M4 · equipo
        backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),  # §M2 · archivos limitados al proyecto
        permissions=PERMISOS_PRINCIPAL,                                   # §M2 · solo escribe en /informes/
        middleware=[CodeInterpreterMiddleware()],                         # §M2 · intérprete para el cálculo
        skills=["/skills"],                                               # §M3 · skills
        memory=["/AGENTS.md"],                                            # §M3 · memoria
        interrupt_on={"enviar_correo": APROBAR_EDITAR_RECHAZAR},          # §M1 · aprobación humana
        checkpointer=MemorySaver() if con_checkpointer else None,         # §M1 · hilos (en proceso)
        name=NOMBRE_AGENTE,
    )
    return agente.with_config({"recursion_limit": 60})
```

⚠️ El *checkpointer* solo se pasa **en el mismo proceso**: con `langgraph dev` lo aporta el servidor (pasar uno propio es un error del Módulo 5).
📘 **Comprobado:** con `create_deep_agent` por defecto, el estado que devuelve `ainvoke(version="v2")` contiene **solo `messages`**: la lista de tareas no aparece como `result["todos"]` (en el Módulo 4 sí, con `TodoListMiddleware` explícito). Por eso el ejemplo cuenta las llamadas a `write_todos` en vez de leer `todos`.

### 3.6 Pedir permiso antes de enviar el correo (M1 · L8)

🎓 `interrupt_on={"enviar_correo": …}` detiene el grafo antes de la acción. En el mismo proceso las pausas llegan en `resultado.interrupts`; con el servidor, en `estado["__interrupt__"]`. En ambos casos se reanuda con `{id_de_la_pausa: {"decisions": [...]}}`.

💻
```python
async def ejecutar_con_aprobaciones(
    agente: Any, texto: str, configuracion: Dict[str, Any], decidir: Callable[[Dict[str, Any]], Dict[str, Any]]
) -> Dict[str, Any]:
    """Ejecuta el agente en el mismo proceso resolviendo todas las pausas de aprobación.

    Args:
        agente: Grafo compilado CON ``checkpointer``.
        texto: Petición del usuario.
        configuracion: Configuración con ``thread_id``.
        decidir: Función de decisión por acción.

    Returns:
        Estado final.
    """
    resultado = await agente.ainvoke(pregunta(texto), config=configuracion, version="v2")
    while resultado.interrupts:  # una pausa por cada acción sensible
        respuestas = dict(decisiones_para(i, decidir) for i in resultado.interrupts)
        resultado = await agente.ainvoke(Command(resume=respuestas), config=configuracion, version="v2")
    return estado_de(resultado)
```

### 3.7 Servirlo por HTTP (M5)

🎓 `langgraph.json` apunta a la **fábrica asíncrona** `make_graph`: las tools MCP solo se conocen en ejecución, así que hay que descubrirlas antes de crear el agente. El archivo del propio ejemplo es el módulo del grafo.

💻
```python
def escribir_langgraph_json(carpeta: Path) -> Path:
    """§M5 · Escribe ``langgraph.json`` apuntando a la fábrica ``make_graph`` de ESTE archivo.

    Args:
        carpeta: Carpeta del proyecto.

    Returns:
        Ruta del ``langgraph.json`` creado.
    """
    relativa = Path(os.path.relpath(ESTE_ARCHIVO, carpeta.resolve())).as_posix()
    configuracion: Dict[str, Any] = {"dependencies": ["."], "graphs": {NOMBRE_AGENTE: f"{relativa}:make_graph"}}
    env = RAIZ_CURSO / ".env"
    if env.exists():  # el servidor carga las claves de aquí (como "env" en el curso)
        configuracion["env"] = Path(os.path.relpath(env, carpeta.resolve())).as_posix()
    ruta = carpeta / "langgraph.json"
    ruta.write_text(json.dumps(configuracion, indent=2), encoding="utf-8")
    return ruta
```

```python
async def make_graph() -> Any:
    """§M5 · Fábrica asíncrona que ``langgraph dev`` llama al arrancar (la referencia de ``langgraph.json``).

    Se usa una fábrica y no un grafo ya construido porque las herramientas MCP solo se conocen en tiempo
    de ejecución: hay que descubrirlas ANTES de crear el agente.

    Returns:
        Grafo compilado (sin checkpointer propio: lo gestiona el servidor).
    """
    return crear_agente(raiz_proyecto(), await descubrir_herramientas_mcp())
```

⚠️ Dentro de una fábrica asíncrona `langgraph dev` **prohíbe las llamadas bloqueantes** (`Path.cwd()`, importaciones perezosas): por eso las importaciones están al principio del archivo y el directorio de arranque se calcula **al importar** (`DIRECTORIO_DE_ARRANQUE`).
📘 **Comprobado** con `langgraph-cli` y `langgraph-sdk` instalados: el SDK recibe la pausa como `__interrupt__` y se reanuda con `command={"resume": …}`; los mensajes llegan como **diccionarios**, no como objetos (por eso `resumen_de_herramientas` admite ambos).

### 3.8 El mismo agente como proyecto MDA (M6)

🎓 El proyecto gestionado reutiliza `PROMPT_BASE` y `AGENTS_MD` (→ `instructions.md`), `SKILL_INFORME_MD` (→ `skills/`) y el **código fuente** de la tool de correo (`inspect.getsource`). `mda build` lo compila sin desplegar.

💻
```python
def crear_proyecto_mda(carpeta: Path) -> List[Path]:
    """§M6 · Genera la carpeta de un proyecto MDA con los MISMOS textos y la MISMA tool.

    Solo viaja lo que MDA gestiona: el prompt (``instructions.md``), la skill y la tool de correo. Las
    consultas a Chinook las haría el agente desde un sandbox con la base sembrada por ``sandbox/setup.sh``
    (como la base Sakila del Módulo 6); ese sandbox NO se genera aquí.

    Args:
        carpeta: Carpeta del proyecto (se crea si no existe; solo se sobrescriben los archivos generados).

    Returns:
        Las rutas de los archivos escritos.
    """
    instrucciones = (
        "# Analista jefe de ventas de Chinook\n\n" + PROMPT_BASE + "\n\n## Reglas de la casa\n\n"
        + AGENTS_MD.split("\n", 2)[2]
    )
    archivos = {
        "agent.py": PLANTILLA_AGENT_MDA.format(
            codigo_tool=inspect.getsource(_enviar_correo).rstrip().replace("def _enviar_correo", "def enviar_correo"), nombre=NOMBRE_AGENTE, modelo=MODELO_FUERTE
        ),
        "instructions.md": instrucciones,
        "skills/informe-ventas/SKILL.md": SKILL_INFORME_MD,
        "identity.py": (
            '"""Quién puede llamar al despliegue."""\n\n'
            "from managed_deepagents import auth, define_identity\n\n"
            "identity = define_identity(auth=auth.langsmith_api_key())\n"
        ),
        "pyproject.toml": (
            '[project]\nname = "analista-global"\nversion = "0.0.0"\nrequires-python = ">=3.11"\n'
            'dependencies = [\n    "managed-deepagents==0.8.3"\n]\n\n[tool.mda]\npython-version = "3.14"\n'
        ),
        ".gitignore": ".env\n.env.*\n.mda/\n__pycache__/\n",
    }
    escritos = []
    for relativa, texto in archivos.items():
        ruta = carpeta / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8", newline="\n")
        escritos.append(ruta)
    return escritos
```

⚠️ Solo viaja lo que MDA gestiona. Las consultas a Chinook las haría el agente desde un **sandbox** con la base sembrada por `sandbox/setup.sh` (como la Sakila del Módulo 6); ese sandbox **no** se genera aquí. `mda deploy` tampoco se ejecuta: ver el [Módulo 6](../06-Modulo-6-Managed-Deep-Agents/06-Modulo-6-Managed-Deep-Agents-ESTUDIO.md) para esa parte (y para lo que no se ha probado).

---

## 4. Cómo ejecutarlo

```bash
# desde la carpeta de este ejemplo (o desde cualquier otra: las rutas se calculan solas)
python Ejemplo-Global-Modulos-1-a-6.py                      # local + mda (las baratas)
python Ejemplo-Global-Modulos-1-a-6.py local --interactivo  # decides tú cada aprobación
python Ejemplo-Global-Modulos-1-a-6.py servidor             # langgraph dev + SDK
python Ejemplo-Global-Modulos-1-a-6.py mda --carpeta ~/mda  # deja el proyecto MDA en esa carpeta
python Ejemplo-Global-Modulos-1-a-6.py todo                 # las tres
```

| Demo | Módulos | Coste / tiempo | Requisitos | Estado de la prueba |
|---|---|---|---|---|
| `local` | 1–4 | Medio (modelo fuerte + 2 subagentes, 2 turnos) | Clave del modelo; `Chinook.db` (si falta, se omite) | ✅ con modelo simulado |
| `servidor` | 5 | Medio (igual que `local` + arranque del servidor) | Lo anterior + `langgraph-cli[inmem]`; puerto 2024 libre (`GLOBAL_PUERTO`) | ✅ con modelo simulado |
| `mda` | 6 | Ninguno (no llama a ningún modelo) | Comando `mda` (se omite si falta) | ✅ ejecutada con `mda 0.8.3` |

🔍 **Qué verás:** `local` imprime las herramientas MCP descubiertas, la pausa de aprobación del correo, el resumen de herramientas (`write_todos`, `task:consultor-sql`, `eval`, `task:auditor`, `write_file`, `enviar_correo`), el informe guardado y la respuesta del hilo nuevo sobre la firma; `servidor` repite el flujo por HTTP; `mda` lista los 6 archivos y confirma «Compilado sin desplegar».

⚠️ La respuesta del modelo **varía** entre ejecuciones: puede saltarse el auditor, no guardar el informe o no usar `eval`; repite o afina los prompts. Con otros proveedores (DeepSeek, Ollama) cambia `MODELO` y `MODELO_FUERTE`; los modelos pequeños fallan más con las tools y con el intérprete.

---

## 5. Resumen de conceptos

| Módulo | Concepto | Idea clave |
|---|---|---|
| 1 | Modelo, prompt, tools, MCP | `create_deep_agent(model, system_prompt, tools)`; las tools MCP se descubren en vivo |
| 1 | Hilos y aprobación | `thread_id` + *checkpointer*; `interrupt_on` → approve / edit / reject |
| 2 | Backend y permisos | Primera regla que coincide gana; deniega escribir fuera de `/informes/**` |
| 2 | Intérprete | `eval` para cálculos exactos |
| 3 | Skills y memoria | `skills=` (bajo demanda) y `memory=` (siempre en el prompt) |
| 4 | Subagentes | Contexto aislado; `tools`/`model` reemplazan lo heredado |
| 5 | Servidor | `langgraph.json` + fábrica asíncrona; el servidor aporta la persistencia |
| 5 | SDK | `runs.wait` → `__interrupt__` → `command={"resume": …}` |
| 6 | MDA | `define_deep_agent`; prompt y skills en Context Hub, código con `mda deploy` |

## 6. Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `BlockingError` al arrancar `langgraph dev` | Llamada bloqueante dentro de la fábrica asíncrona: importa arriba y calcula rutas fuera |
| Pasar `checkpointer` con el servidor | El servidor ya lo aporta |
| El agente escribe donde no debe | Falta la regla `deny` final o está antes de la `allow` |
| `result["todos"]` no existe | Con el agente por defecto el estado solo trae `messages`; cuenta `write_todos` |
| Las tools MCP fallan con `invoke` | Son asíncronas: usa `ainvoke` en todo el flujo |
| `mda` no se encuentra | Instala `managed-deepagents==0.8.3` en el entorno activo (en WSL, el de Linux) |
| Puerto 2024 ocupado | Cierra el `langgraph dev` anterior o define `GLOBAL_PUERTO` |

---

## Fuentes

**Del curso:** las lecciones de los seis módulos, recogidas en `_archivo/transcripciones-originales/` y explicadas en las guías enlazadas arriba; la documentación oficial que cada una cita ([Deep Agents](https://docs.langchain.com/oss/python/deepagents/overview) · [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [Skills](https://docs.langchain.com/oss/python/deepagents/skills) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [Managed Deep Agents](https://docs.langchain.com/langsmith/managed-deep-agents)).

**Verificación de los apartados 📘:** comportamiento comprobado ejecutando `deepagents 0.7.32`, `langchain-quickjs 0.3.10`, `langchain-mcp-adapters 0.3.2`, `langgraph-cli 0.4.40` / `langgraph-sdk 0.4.10` y `managed-deepagents 0.8.3` con un modelo simulado. No se contrastaron con el repositorio del curso ni con claves reales.

**Tu material:** [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) · [`../models.py`](../models.py)

**Anterior:** [Módulo 6 · Managed Deep Agents](../06-Modulo-6-Managed-Deep-Agents/06-Modulo-6-Managed-Deep-Agents-ESTUDIO.md) · **Fin del curso.**
