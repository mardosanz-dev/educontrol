
# 🎓 EduControl IA

## Descripción del proyecto

EduControl IA es un asistente académico inteligente que permite
a los estudiantes consultar su información académica mediante
inteligencia artificial y el protocolo MCP (Model Context Protocol).

El sistema integra autenticación de usuarios, bases de datos,
herramientas de consulta académica y una plataforma de pagos
para la contratación de suscripciones Premium.

## Objetivo

Desarrollar un asistente académico inteligente que facilite
el acceso a la información escolar, proporcionando consultas
seguras, análisis del rendimiento y recomendaciones académicas
mediante inteligencia artificial.

## Características implementadas

- Autenticación de usuarios mediante Supabase Auth.
- Inicio y cierre de sesión.
- Consulta de calificaciones.
- Cálculo del promedio general.
- Consulta del perfil académico.
- Recomendaciones académicas personalizadas.
- Control de acceso por estudiante.
- Integración de herramientas mediante MCP.
- Modelo de inteligencia artificial de respaldo automático.
- Manejo de errores y disponibilidad del servicio.
- Interfaz gráfica desarrollada con Streamlit.
- Integración de pagos mediante Stripe Checkout.
- Contratación de suscripciones en un entorno de pruebas.
- Verificación de pagos e identidad del comprador.
- Registro de suscripciones en Supabase.
- Visualización del estado de la suscripción.

## Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.15.2 | Lenguaje de programación |
| Streamlit | Interfaz gráfica |
| Google Gemini | Inteligencia artificial |
| MCP | Comunicación con herramientas académicas |
| Supabase Auth | Autenticación de usuarios |
| Supabase PostgreSQL | Perfiles, planes y suscripciones |
| SQLite | Información académica |
| Stripe | Procesamiento de pagos y suscripciones |
| Git | Control de versiones |
| GitHub | Repositorio del proyecto |

## Arquitectura del sistema

```mermaid
flowchart TD
    A[Estudiante] --> B[Interfaz Streamlit]
    B --> C[Supabase Auth]
    B --> D[Cliente MCP]
    D <--> E[Google Gemini]
    D <--> F[Servidor MCP]
    F --> G[SQLite]
    F --> H[Supabase PostgreSQL]
    B --> I[Stripe Checkout]
    I --> J[Verificación del pago]
    J --> H
    B --> H
```

El estudiante inicia sesión mediante Supabase Auth y realiza
consultas desde la interfaz de Streamlit.

El cliente MCP establece la comunicación entre Gemini y el
servidor MCP, permitiendo consultar información académica
almacenada en SQLite.

Supabase almacena los perfiles, planes y suscripciones.

Stripe permite realizar pagos simulados para contratar el
plan Premium. Los pagos son verificados antes de registrar
la suscripción correspondiente en Supabase.

## Herramientas MCP

| Herramienta | Descripción |
|---|---|
| comprobar_servidor | Comprueba la disponibilidad del servidor MCP. |
| consultar_calificaciones | Obtiene las calificaciones del estudiante autorizado. |
| calcular_promedio | Calcula el promedio general del estudiante. |
| consultar_perfil | Consulta la información del perfil académico. |

Las herramientas académicas cuentan con validaciones de
identidad y permisos para evitar consultas no autorizadas.

## Bases de datos

### SQLite

Almacena la información académica utilizada por el asistente,
incluyendo estudiantes y calificaciones.

Archivo de base de datos:

`escuela.db`

### Supabase PostgreSQL

Almacena la información relacionada con los usuarios y
las suscripciones del sistema.

Tablas principales:

- `perfiles`: información y roles de los usuarios.
- `planes`: catálogo de planes disponibles.
- `suscripciones`: registro y estado de las suscripciones.

## Modelos de inteligencia artificial

- Modelo principal: `gemini-3.5-flash-lite`.
- Modelo de respaldo: `gemini-3.5-flash`.

El sistema utiliza un modelo alternativo cuando el modelo
principal presenta determinados errores de disponibilidad.

## Planes de suscripción

| Plan | Precio | Descripción |
|---|---|---|
| Gratuito | $0.00 MXN | Consultas académicas básicas |
| Premium | $49.00 MXN al mes | Análisis y recomendaciones avanzadas |

Actualmente se encuentra implementada la contratación,
verificación, almacenamiento y visualización de la
suscripción Premium.

La diferenciación efectiva de las funcionalidades según
el plan contratado se encuentra pendiente de implementación.

## Integración con Stripe

La plataforma utiliza Stripe Checkout en un entorno de
pruebas (sandbox).

El flujo de contratación es el siguiente:

1. El estudiante inicia sesión en EduControl IA.
2. Selecciona la opción Contratar Premium.
3. El sistema genera una sesión de pago en Stripe.
4. El estudiante completa un pago simulado.
5. Stripe redirige al estudiante a EduControl IA.
6. El sistema verifica el pago y la identidad del comprador.
7. La suscripción se registra en Supabase.
8. La interfaz muestra el estado de la suscripción.

No se realizan cargos con dinero real.

### Datos para realizar un pago de prueba

| Campo | Valor |
|---|---|
| Número de tarjeta | 4242 4242 4242 4242 |
| Fecha de vencimiento | 12/30 |
| Código de seguridad | 123 |
| Titular | Estudiante de prueba |
| País | México |

Estos datos deben utilizarse exclusivamente en el entorno
de pruebas de Stripe.

## Estructura del proyecto

```text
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
├── prueba_gemini.py
├── prueba_login.py
├── prueba_mcp_supabase.py
├── prueba_stripe.py
├── prueba_verificar_pago.py
├── prueba_suscripcion.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Instalación

### 1. Clonar el repositorio

Clonar el repositorio desde GitHub y abrir la carpeta
EduControl-IA en Visual Studio Code.

### 2. Crear el entorno virtual

```powershell
python -m venv .venv
```

### 3. Activar el entorno virtual en Windows

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar las dependencias

```powershell
python -m pip install -r requirements.txt
```

### 5. Configurar las variables de entorno

Crear una copia del archivo `.env.example` con el nombre `.env`.

```powershell
Copy-Item .env.example .env
```

Completar las siguientes variables:

```dotenv
GEMINI_API_KEY=
SUPABASE_URL=
SUPABASE_KEY=
SUPABASE_SERVICE_ROLE_KEY=
STRIPE_SECRET_KEY=
STRIPE_PRICE_ID=
```

| Variable | Descripción |
|---|---|
| GEMINI_API_KEY | Clave de acceso a Google Gemini |
| SUPABASE_URL | URL del proyecto Supabase |
| SUPABASE_KEY | Clave pública de Supabase |
| SUPABASE_SERVICE_ROLE_KEY | Clave administrativa de uso exclusivo del servidor |
| STRIPE_SECRET_KEY | Clave secreta de Stripe en modo de prueba |
| STRIPE_PRICE_ID | Identificador del precio del plan Premium |

Las credenciales deben obtenerse de los servicios
correspondientes y mantenerse fuera del repositorio.

La clave administrativa de Supabase nunca debe exponerse
al navegador ni utilizarse como clave del cliente normal.

### 6. Preparar Supabase

Para ejecutar el sistema se requiere un proyecto Supabase
previamente configurado con:

- Autenticación mediante correo electrónico y contraseña.
- Usuarios de prueba.
- Tabla de perfiles.
- Tabla de planes.
- Tabla de suscripciones.
- Políticas de seguridad RLS.
- Permisos correspondientes para las operaciones del servidor.

El evaluador deberá utilizar un entorno autorizado o
configurar su propio proyecto con la estructura requerida.


La estructura de la base de datos se encuentra disponible
en el archivo `supabase_schema.sql`.

Para configurar un proyecto nuevo de Supabase:

1. Abrir el SQL Editor de Supabase.
2. Copiar el contenido de `supabase_schema.sql`.
3. Ejecutar el script.
4. Crear los usuarios de prueba mediante Supabase Auth.
5. Registrar sus perfiles y asociarlos con los
   identificadores de estudiantes de SQLite.

El archivo SQL no contiene credenciales ni datos
personales de los usuarios.

### 7. Configurar Stripe

Se requiere una cuenta de Stripe en modo de prueba con
un producto configurado de la siguiente manera:

- Producto: EduControl IA Premium.
- Precio: $49.00 MXN.
- Tipo de cobro: recurrente.
- Periodicidad: mensual.

### 8. Crear la base de datos local

```powershell
python crear_bd.py
```

### 9. Ejecutar la aplicación

```powershell
python -m streamlit run app.py
```

Abrir la siguiente dirección en el navegador:

http://localhost:8501

## Seguridad

El sistema incorpora las siguientes medidas de seguridad:

- Autenticación mediante Supabase Auth.
- Validación de identidad del estudiante.
- Restricción de acceso a información académica ajena.
- Validación de roles de usuario.
- Políticas Row Level Security (RLS) en Supabase.
- Verificación del estado del pago mediante la API de Stripe.
- Validación del correo y del identificador del estudiante.
- Validación del producto y precio contratado.
- Validación del estado de la suscripción.
- Protección de credenciales mediante variables de entorno.
- Uso exclusivo del entorno de pruebas para los pagos.

Los archivos con credenciales y los entornos virtuales
no deben incluirse en el repositorio.

## Pruebas realizadas

| Prueba | Resultado |
|---|---|
| Inicio de sesión válido | Exitosa |
| Conexión con Supabase | Exitosa |
| Conexión con Gemini | Exitosa |
| Funcionamiento del modelo de respaldo | Exitosa |
| Comunicación con el servidor MCP | Exitosa |
| Consulta de calificaciones | Exitosa |
| Cálculo del promedio | Exitosa |
| Consulta del perfil | Exitosa |
| Recomendaciones académicas | Exitosa |
| Restricción de información de otros estudiantes | Exitosa |
| Conexión con Stripe | Exitosa |
| Generación de sesión de pago | Exitosa |
| Pago simulado | Exitosa |
| Verificación de pago completado | Exitosa |
| Rechazo de pago no completado | Exitosa |
| Registro de suscripción en Supabase | Exitosa |
| Prevención de registros duplicados | Exitosa |
| Visualización de suscripción activa | Exitosa |
| Funcionamiento del chatbot después de integrar Stripe | Exitosa |

## Ejecución de pruebas

### Inteligencia artificial

```powershell
python prueba_gemini.py
```

### Autenticación

```powershell
python prueba_login.py
```

### Comunicación MCP y Supabase

```powershell
python prueba_mcp_supabase.py
```

### Generación de sesión de pago

```powershell
python prueba_stripe.py
```

### Verificación de pago

```powershell
python prueba_verificar_pago.py
```

### Registro de suscripción

```powershell
python prueba_suscripcion.py
```

Las pruebas requieren credenciales válidas y, según el
caso, un usuario de prueba o una sesión de Stripe.

## Estado del proyecto

### Avance 2

- [x] Aplicación parcialmente funcional.
- [x] Autenticación de usuarios.
- [x] Conexión con dos bases de datos.
- [x] Implementación de herramientas MCP.
- [x] Integración de inteligencia artificial.
- [x] Primer flujo funcional del chatbot.
- [x] Integración de pagos en sandbox.
- [x] Verificación de pagos.
- [x] Registro de suscripciones.
- [x] Visualización del plan contratado.
- [x] Documentación inicial del proyecto.

### Funcionalidades pendientes

- [ ] Diferenciación de funcionalidades por plan.
- [ ] Restricción de herramientas Premium.
- [ ] Implementación de webhooks de Stripe.
- [ ] Sincronización de renovaciones y cancelaciones.
- [ ] Gestión de vencimientos de suscripciones.
- [ ] Pruebas finales del sistema.

## Integrantes

- Mauricio Ontiveros Ornelas.
- Jair Mardoqueo Sanchez Villa.

## Versión

1.0.0 - Avance 2

## Aviso

EduControl IA es un proyecto desarrollado con fines
académicos. La integración de pagos funciona exclusivamente
en un entorno de pruebas y no realiza cobros reales.
