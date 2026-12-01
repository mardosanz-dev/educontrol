
-- =============================================
-- EduControl IA
-- Estructura de la base de datos Supabase
-- Versión 1.0.0 - Avance 2
-- =============================================

BEGIN;

-- =============================================
-- 1. TABLA DE PERFILES
-- =============================================

CREATE TABLE IF NOT EXISTS public.perfiles (
    id UUID PRIMARY KEY
        REFERENCES auth.users(id) ON DELETE CASCADE,

    nombre TEXT NOT NULL,
    correo TEXT,

    rol TEXT NOT NULL DEFAULT 'estudiante'
        CHECK (rol IN (
            'estudiante',
            'docente',
            'administrador'
        )),

    estudiante_id INTEGER UNIQUE,
    fecha_creacion TIMESTAMPTZ DEFAULT NOW()
);

-- =============================================
-- 2. TABLA DE PLANES
-- =============================================

CREATE TABLE IF NOT EXISTS public.planes (
    id INTEGER GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    nombre TEXT UNIQUE NOT NULL,
    precio NUMERIC(10,2) NOT NULL,
    descripcion TEXT
);

-- =============================================
-- 3. TABLA DE SUSCRIPCIONES
-- =============================================

CREATE TABLE IF NOT EXISTS public.suscripciones (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    usuario_id UUID UNIQUE
        REFERENCES public.perfiles(id)
        ON DELETE CASCADE,

    plan_id INTEGER
        REFERENCES public.planes(id),

    estado TEXT DEFAULT 'activo',

    stripe_subscription_id TEXT UNIQUE,
    stripe_session_id TEXT UNIQUE,
    stripe_customer_id TEXT,

    importe NUMERIC(10,2),
    moneda TEXT,

    fecha_inicio TIMESTAMPTZ DEFAULT NOW(),
    fecha_vencimiento TIMESTAMPTZ
);

-- =============================================
-- 4. REGISTROS INICIALES
-- =============================================

INSERT INTO public.planes (
    nombre,
    precio,
    descripcion
)
VALUES
    (
        'Gratuito',
        0.00,
        'Consultas académicas básicas'
    ),
    (
        'Premium',
        49.00,
        'Análisis académico avanzado'
    )
ON CONFLICT (nombre) DO NOTHING;

-- =============================================
-- 5. ACTIVAR ROW LEVEL SECURITY (RLS)
-- =============================================

ALTER TABLE public.perfiles
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.planes
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.suscripciones
ENABLE ROW LEVEL SECURITY;

-- =============================================
-- 6. POLÍTICAS DE SEGURIDAD
-- =============================================

-- Cada usuario puede consultar su propio perfil.

DROP POLICY IF EXISTS "Consultar perfil propio"
ON public.perfiles;

CREATE POLICY "Consultar perfil propio"
ON public.perfiles
FOR SELECT
TO authenticated
USING (auth.uid() = id);

-- Los usuarios autenticados pueden consultar
-- los planes disponibles.

DROP POLICY IF EXISTS "Consultar planes"
ON public.planes;

CREATE POLICY "Consultar planes"
ON public.planes
FOR SELECT
TO authenticated
USING (true);

-- Cada usuario puede consultar únicamente
-- su propia suscripción.

DROP POLICY IF EXISTS "Consultar suscripcion propia"
ON public.suscripciones;

CREATE POLICY "Consultar suscripcion propia"
ON public.suscripciones
FOR SELECT
TO authenticated
USING (auth.uid() = usuario_id);

-- =============================================
-- 7. PERMISOS DE ACCESO
-- =============================================

REVOKE ALL ON TABLE
    public.perfiles,
    public.planes,
    public.suscripciones
FROM PUBLIC, anon, authenticated;

-- Permisos para usuarios autenticados.

GRANT USAGE ON SCHEMA public
TO authenticated;

GRANT SELECT ON TABLE
    public.perfiles,
    public.planes,
    public.suscripciones
TO authenticated;

-- Permisos administrativos para el servidor.

GRANT USAGE ON SCHEMA public
TO service_role;

GRANT ALL PRIVILEGES ON TABLE
    public.perfiles,
    public.planes,
    public.suscripciones
TO service_role;

GRANT USAGE, SELECT ON SEQUENCE
    public.planes_id_seq
TO service_role;

COMMIT;

-- =============================================
-- FIN DEL SCRIPT
-- =============================================
