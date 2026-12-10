🎓 EduControl IA
🌐 Despliegue en producción
URL pública de la aplicación: https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app

Plataforma de despliegue: Streamlit Community Cloud (conectado directamente al repositorio en GitHub).

Entorno de pagos: Stripe Checkout en modo de pruebas (test / sandbox), listo para migración a modo real (live).

Nota para el evaluador: La base de datos local escuela.db se inicializa y puebla automáticamente en el servidor al arrancar la aplicación (crear_bd.py), mientras que la autenticación, perfiles y suscripciones operan en tiempo real contra Supabase PostgreSQL.

Descripción del proyecto
EduControl IA es un asistente académico inteligente que permite
a los estudiantes consultar su información académica mediante
inteligencia artificial y el protocolo MCP (Model Context Protocol).

El sistema integra autenticación de usuarios, dos bases de datos
(SQLite y Supabase PostgreSQL), herramientas de consulta académica
y una plataforma de pagos (Stripe) para la contratación y validación
de suscripciones Premium.

Objetivo
Desarrollar un asistente académico inteligente que facilite
el acceso a la información escolar, proporcionando consultas
seguras, análisis del rendimiento y recomendaciones académicas
mediante inteligencia artificial, con control de acceso diferenciado
por nivel de suscripción.

Características implementadas
Despliegue funcional en producción mediante Streamlit Community Cloud.

Autenticación de usuarios mediante Supabase Auth.

Inicio y cierre de sesión con protección por límite de intentos fallidos (MAX_INTENTOS_LOGIN = 5).

Consulta de calificaciones exactas (SQLite).

Cálculo del promedio general (SQLite).

Análisis integral del rendimiento académico (mejor materia, área a reforzar y materias en riesgo) exclusivo para Plan Premium.

Consulta del perfil académico (Supabase).

Consulta del estado de suscripción y catálogo de planes disponibles (Supabase).

Diferenciación estricta entre Plan Gratuito (solo datos objetivos) y Plan Premium (análisis y recomendaciones personalizadas).

Control de acceso por estudiante y validación de sesión en cada herramienta MCP.

Integración de 7 herramientas mediante MCP conectadas a SQLite y Supabase.

Modelo de inteligencia artificial de respaldo automático ante errores de disponibilidad.

Interfaz gráfica desarrollada con Streamlit con botones de consulta rápida adaptados al plan activo.

Integración de pagos mediante Stripe Checkout en entorno de pruebas (sandbox).

Verificación de pagos, identidad del comprador y prevención de registros duplicados en Supabase.

Tecnologías utilizadas
Tecnología	Función
Python 3.11 / 3.12	Lenguaje de programación (entorno de producción)
Streamlit	Interfaz gráfica web y despliegue en Streamlit Community Cloud
Google Gemini	Inteligencia artificial y procesamiento de lenguaje natural
MCP (FastMCP)	Comunicación estructurada con herramientas académicas
Supabase Auth	Autenticación de usuarios y emisión de tokens JWT
Supabase PostgreSQL	Almacenamiento de perfiles, roles, planes y suscripciones
SQLite	Almacenamiento de calificaciones académicas (escuela.db)
Stripe	Procesamiento de pagos y suscripciones recurrentes
Git / GitHub	Control de versiones y despliegue continuo
Arquitectura del sistema
Mermaid
flowchart TD
    A[Estudiante] --> B[Interfaz Streamlit en Producción]
    B --> C[Supabase Auth]
    B --> D[Cliente MCP]
    D <--> E[Google Gemini]
    D <--> F[Servidor MCP]
    F --> G[SQLite - escuela.db]
    F --> H[Supabase PostgreSQL]
    B --> I[Stripe Checkout]
    I --> J[Verificación del pago]
    J --> H
    B --> H
El estudiante inicia sesión mediante Supabase Auth y realiza consultas desde la interfaz de Streamlit.

El cliente MCP establece la comunicación entre Gemini y el servidor MCP, inyectando el token autorizado del estudiante (EDUCONTROL_ACCESS_TOKEN), su estudiante_id y el estado real de suscripción (Gratuito o Premium) para consultar información académica almacenada en SQLite y datos de suscripción en Supabase.

Stripe permite realizar pagos simulados para contratar el plan Premium. Al regresar de Stripe Checkout, el sistema verifica el session_id contra la API de Stripe antes de registrar la suscripción en Supabase.

Herramientas MCP
El servidor MCP cuenta con 7 herramientas conectadas a las dos bases de datos del sistema (SQLite y Supabase):

Herramienta	Base de datos	Acceso por plan	Descripción
comprobar_servidor	Sistema MCP	Gratuito / Premium	Comprueba la disponibilidad del servidor MCP.
consultar_perfil	Supabase	Gratuito / Premium	Consulta la información del perfil académico del usuario autenticado.
consultar_calificaciones	SQLite	Gratuito / Premium	Obtiene las calificaciones (Matemáticas, Inglés, Español) del estudiante autorizado.
calcular_promedio	SQLite	Gratuito / Premium	Calcula el promedio general del estudiante.
analizar_rendimiento	SQLite	Solo Premium	Analiza fortalezas, materia a reforzar, materias en riesgo y estatus académico.
consultar_suscripcion	Supabase	Gratuito / Premium	Consulta el plan activo (Gratuito o Premium), estado y vencimiento.
consultar_planes	Supabase	Gratuito / Premium	Lista los planes y precios disponibles en EduControl IA.
Todas las herramientas validan la sesión activa mediante Supabase Auth (get_user) y comprueban que el estudiante_id coincida con el usuario autenticado para impedir el acceso a datos de terceros.

Bases de datos
SQLite
Almacena la información académica utilizada por el asistente, incluyendo los registros de estudiantes y sus calificaciones. En el entorno de producción se inicializa automáticamente mediante crear_bd.py si el archivo escuela.db no existe.

Archivo de base de datos: escuela.db

Supabase PostgreSQL
Almacena la información relacionada con los usuarios, roles y suscripciones del sistema:

perfiles: datos del usuario, rol (estudiante) y vinculación con estudiante_id.

planes: catálogo de planes disponibles (Gratuito y Premium).

suscripciones: historial y estado de las suscripciones activas de cada usuario.

Modelos de inteligencia artificial
Modelo principal: gemini-3.5-flash-lite.

Modelos de respaldo: gemini-3.5-flash, gemini-2.5-flash, gemini-2.0-flash.

El sistema conmuta automáticamente al siguiente modelo de respaldo cuando ocurre un error de disponibilidad (503 UNAVAILABLE) o límite de cuota (429 RESOURCE_EXHAUSTED).

Planes de suscripción
Plan	Precio	Alcance funcional
Gratuito	$0.00 MXN	Consulta de calificaciones exactas, promedio general numérico, perfil académico y catálogo de planes. Bloquea análisis de rendimiento y recomendaciones personalizadas.
Premium	$49.00 MXN / mes	Incluye todas las funciones básicas más la herramienta analizar_rendimiento y recomendaciones personalizadas de estudio generadas por IA.
Integración con Stripe (Modo Pruebas / Sandbox)
La plataforma utiliza Stripe Checkout en un entorno de pruebas (sandbox) sin cargos reales:

El estudiante inicia sesión en EduControl IA.

Selecciona 💳 Contratar Premium en el menú lateral y hace clic en Continuar al pago.

El sistema genera una sesión de Stripe Checkout (mode="subscription") vinculada al correo y estudiante_id del usuario.

El estudiante completa el pago con tarjeta de prueba.

Stripe redirige al estudiante a [https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app/?pago=exitoso&session_id=](https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app/?pago=exitoso&session_id=){CHECKOUT_SESSION_ID}.

El sistema verifica el estado paid de la sesión en Stripe y valida la identidad del comprador.

La suscripción se registra en Supabase y desbloquea inmediatamente las funciones Premium.

Datos para realizar un pago de prueba
Campo	Valor
Número de tarjeta	4242 4242 4242 4242
Fecha de vencimiento	12/30
Código de seguridad (CVC)	123
Titular	Estudiante de prueba
País	México
Configuración del proveedor real de pagos (Stripe Live / Producción)
Para migrar EduControl IA del entorno de pruebas (sandbox) a cobros reales en producción con Stripe Live, se deben realizar los siguientes pasos sin modificar la arquitectura del sistema:

Activación de la cuenta comercial en Stripe:

Completar la verificación de identidad, datos fiscales y cuenta bancaria receptora en el panel de Stripe (Dashboard → Activate payments).

Creación del producto y precio en modo Live:

Desactivar el interruptor Test mode en el panel de Stripe.

Crear el producto EduControl IA Premium con cobro recurrente mensual de $49.00 MXN y copiar su nuevo identificador (price_... de producción).

Actualización de credenciales en los secretos del servidor (Secrets / .env):

Sustituir la clave secreta de pruebas (sk_test_...) por la clave secreta real (sk_live_...) en STRIPE_SECRET_KEY.

Actualizar STRIPE_PRICE_ID con el ID del precio creado en modo Live.

Configurar URL_APP con el dominio HTTPS definitivo de producción ([https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app](https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app)).

Configuración de Webhooks en producción (STRIPE_WEBHOOK_SECRET):

Registrar un endpoint HTTPS en Developers → Webhooks de Stripe escuchando los eventos checkout.session.completed, invoice.paid y customer.subscription.deleted para renovar o cancelar automáticamente el campo estado y fecha_vencimiento en Supabase sin depender únicamente de la redirección del navegador.

Guardar el secreto de firma del webhook (whsec_...) en la variable STRIPE_WEBHOOK_SECRET y validar la firma criptográfica (stripe.Webhook.construct_event) además de comprobar session.livemode == True.

Estructura del proyecto
Plaintext
EduControl-IA/
├── app.py
├── autenticacion.py
├── cliente_mcp.py
├── conexion_supabase.py
├── crear_bd.py
├── modelos_gemini.py
├── servidor_mcp.py
├── pagos.py
├── suscripciones.py
├── supabase_schema.sql
├── prueba_avance3.py
├── prueba_gemini.py
├── prueba_login.py
├── prueba_mcp_supabase.py
├── prueba_stripe.py
├── prueba_verificar_pago.py
├── prueba_suscripcion.py
├── evidencias/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
Instalación y ejecución local
1. Clonar el repositorio
PowerShell
git clone https://github.com/mardosanz-dev/EduControl-IA.git
cd EduControl-IA
2. Crear y activar el entorno virtual
PowerShell
python -m venv venv
venv\Scripts\activate
3. Instalar las dependencias
PowerShell
python -m pip install -r requirements.txt
4. Configurar las variables de entorno
Crear una copia de .env.example llamada .env y completar las credenciales:

Fragmento de código
GEMINI_API_KEY=
SUPABASE_URL=
SUPABASE_KEY=
SUPABASE_SERVICE_ROLE_KEY=
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET=
STRIPE_PRICE_ID=
URL_APP=http://localhost:8501
Variable	Descripción
GEMINI_API_KEY	Clave de acceso a Google Gemini
SUPABASE_URL	URL del proyecto Supabase
SUPABASE_KEY	Clave pública de Supabase
SUPABASE_SERVICE_ROLE_KEY	Clave administrativa de uso exclusivo del servidor
STRIPE_SECRET_KEY	Clave secreta de Stripe (sk_test_... en pruebas o sk_live_... en producción)
STRIPE_WEBHOOK_SECRET	Secreto de firma de webhooks de Stripe (whsec_...)
STRIPE_PRICE_ID	Identificador del precio recurrente del plan Premium (price_...)
URL_APP	URL base de la aplicación para redirecciones de Stripe http://localhost:8501 en local o [https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app]
5. Preparar Supabase
Abrir el SQL Editor de Supabase y ejecutar el contenido de supabase_schema.sql.

Crear los usuarios de prueba en Supabase Auth y vincular sus perfiles con los estudiante_id correspondientes.

6. Crear la base de datos local y ejecutar
PowerShell
python crear_bd.py
streamlit run app.py
Abrir en el navegador: http://localhost:8501

Seguridad
Autenticación mediante Supabase Auth con protección contra fuerza bruta (MAX_INTENTOS_LOGIN = 5).

Validación de identidad y rol del estudiante tanto en la interfaz como dentro de cada herramienta del servidor MCP.

Políticas Row Level Security (RLS) en Supabase.

Bloqueo estricto de funciones Premium (analizar_rendimiento y recomendaciones) para usuarios en Plan Gratuito.

Verificación del estado del pago mediante la API de Stripe, validación de correo e identificador del estudiante y prevención de registros duplicados.

Gestión de credenciales mediante .env en local y Secrets cifrados en Streamlit Community Cloud.

Pruebas realizadas
Prueba	Resultado
Inicio de sesión válido y bloqueo por intentos fallidos	Exitosa
Conexión con Supabase y SQLite en entorno local y producción	Exitosa
Conexión con Gemini y conmutación automática a modelos de respaldo	Exitosa
Comunicación con el servidor MCP (7 herramientas)	Exitosa
Consulta de calificaciones y cálculo de promedio general	Exitosa
Bloqueo de análisis y consejos en Plan Gratuito	Exitosa
Desbloqueo de análisis integral y recomendaciones en Plan Premium	Exitosa
Restricción de acceso a información de otros estudiantes	Exitosa
Generación de sesión de pago en Stripe Checkout	Exitosa
Pago simulado y redirección a URL de producción	Exitosa
Verificación de pago, prevención de duplicados y registro en Supabase	Exitosa
Despliegue funcional en Streamlit Community Cloud	Exitosa
Ejecución de pruebas automatizadas
PowerShell
python prueba_avance3.py
python prueba_gemini.py
python prueba_login.py
python prueba_mcp_supabase.py
python prueba_stripe.py
python prueba_verificar_pago.py
python prueba_suscripcion.py
Estado del proyecto
Avance 2
[x] Aplicación parcialmente funcional con autenticación, dos bases de datos, herramientas MCP, Gemini y pagos en sandbox.

Avance 3
[x] Servidor MCP ampliado a 7 herramientas, contexto autorizado por usuario, refuerzo de seguridad y pruebas integrales (prueba_avance3.py).

Entrega Final
[x] Despliegue en producción en Streamlit Community Cloud ([https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app/](https://educontrol-qm2vyjcxsg8rmiytjq2vsg.streamlit.app/)).

[x] Auto-inicialización de escuela.db en servidor remoto.

[x] Diferenciación estricta entre Plan Gratuito y Plan Premium.

[x] Flujo completo de pago y validación de suscripción en producción (modo prueba).

[x] Documentación de migración a Stripe Live (producción real) y evidencias finales.

Integrantes
Mauricio Ontiveros Ornelas.

Jair Mardoqueo Sanchez Villa.

Versión
2.0.0 - Entrega Final

Aviso
EduControl IA es un proyecto desarrollado con fines académicos. La integración de pagos opera actualmente en el entorno de pruebas (sandbox) de Stripe y no realiza cargos con dinero real.