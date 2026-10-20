# Guía oficial del examen LCAE (LangChain Certified Agent Engineer)

> **Fuentes:** [Exam Guide (PDF)](https://pub-dffa5f25c09c49488e245c43fcd4d0b5.r2.dev/exam_guide.pdf) y [página de la certificación](https://academy.langchain.com/pages/certifications-lcae).
> **Nota de fidelidad:** ambas fuentes se leyeron mediante una herramienta que devuelve un **resumen automático** (no el texto íntegro). Los datos pueden tener errores u omisiones. **Verifica todo contra los originales antes de reservar el examen**, sobre todo precio, nota de corte y normas de supervisión.
> Este documento es una guía de preparación, **no** es el examen oficial.

## Datos básicos

| Concepto | Dato | Fuente |
|---|---|---|
| Preguntas | 40, test (10 por sección) | Guía y página |
| Duración | 120 min (≈135 min de sesión incluyendo verificación) | Página |
| Aprobado | **28/40 (70 %)** según la página; la guía indica que la nota **no figura** en ella | Discrepancia ↓ |
| Precio | 99 USD | Página |
| Validez | 24 meses | Página |
| Idioma | Inglés | Página |
| Modalidad | Online, individual, supervisado en directo (Talview) | Guía y página |
| Resultados | En un máximo de 72 h | Página |

**Discrepancia a tener en cuenta:** la guía no menciona la nota de corte y la página sí (28/40). Confírmalo antes del examen.

## Dominios evaluados (25 % cada uno, ciclo ADLC)

### 1. Build
`create_agent` vs `deepagents`, middleware, ingeniería de contexto para agentes de larga ejecución, `AGENTS.md` y `SKILL.md`, sandboxing.

### 2. Test
Evaluadores basados en código vs LLM-as-judge, evaluadores online vs offline, ejecutar e interpretar experimentos, alineación de evaluadores, añadir ejemplos a un dataset.

### 3. Deploy
Terminología (graph, deployment, revision, assistant, thread, run), servicio multirregión, gestión de secretos, autenticación vs autorización, durabilidad del almacenamiento.

### 4. Monitor
Leer trazas, agrupar trazas en threads, seguimiento de costes y de sentimiento de usuario, Online Evals vs Insights, alertas.

## Cursos recomendados por dominio

| Dominio | Curso recomendado (según la guía) |
|---|---|
| Build | LangChain Foundations; Deep Agents Foundations |
| Test | Building Reliable Agents |
| Deploy | LangSmith Deployment Foundations |
| Monitor | Monitoring Production Agents |

La página de la certificación enumera 5 cursos gratuitos (también en paquete): *Introduction to LangChain (Python)*, *Introduction to Deep Agents*, *Building Reliable Agents with LangSmith*, *Monitoring Production Agents* e *Introduction to LangSmith Deployment*.

## Recursos permitidos y prohibidos

- **Semi-open-book.** Permitido: `smith.langchain.com`, `docs.langchain.com`, `academy.langchain.com`.
- Cada candidato recibe una **organización de LangSmith propia** para el examen.
- **Prohibido:** búsqueda web, herramientas de IA (incluido el asistente IA de la documentación), agentes/automatización de navegador, segunda pantalla, comunicación con terceros.

## Logística y supervisión

- Conéctate **15 min antes**; más de 10 min tarde = no presentado.
- Unas 2 h antes llegan la invitación de la plataforma supervisada y la invitación a la organización de LangSmith (si faltan: support@talview.com).
- Si aparece «invitation no longer available»: cierra sesión de organizaciones SSO y acepta la invitación con el correo/Google.
- Mesa y silla (no cama ni sofá); escaneo de la sala a 360°; red estable (si la sesión termina por tu conexión **no hay reembolso**).
- Documento de identidad oficial/laboral con el mismo nombre.
- Sin más dispositivos a menos de 2 m salvo un portátil/monitor, un móvil como cámara del entorno y ayudas de accesibilidad.
- Sin notas ni papel. **Sin pausas** (el reloj no se detiene y se registra incidencia).
- Adaptaciones: solicitarlas a support@talview.com **antes** de reservar.

## Reserva, cambios y repeticiones

- Registro mediante enlace de Talview; se puede pagar ahora y reservar después, sin caducidad.
- Cancelar/reprogramar desde los botones del correo de confirmación; **no hay cambios en las 48 h previas**.
- Repeticiones ilimitadas. La compra incluye **una repetición gratis** (código a pedir a support@talview.com). Las siguientes cuestan la tarifa completa.
- Cancelaciones de última hora o entrar 15+ min tarde **no** dan derecho a la repetición gratis. Un fallo técnico notificado puede dar una adicional.

## Checklist previa

- [ ] Leída la guía oficial (PDF) completa
- [ ] Verificados precio, nota de corte y normas actuales
- [ ] Completados los 5 cursos recomendados
- [ ] Hecho el practice exam (ver `01-…`)
- [ ] Documento de identidad con tu nombre exacto
- [ ] Sala, mesa y conexión probadas
- [ ] Dirección de correo accesible para las invitaciones (≈2 h antes)

**Siguiente:** `01-Practice-exam-estructura-y-preparacion.md`
