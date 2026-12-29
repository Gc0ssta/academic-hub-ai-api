-- Estrutura inicial do MVP. Inicializar novamente não apaga dados existentes.
BEGIN;

CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 120),
    subject TEXT NOT NULL CHECK(length(trim(subject)) BETWEEN 1 AND 80),
    kind TEXT NOT NULL CHECK(kind IN ('video', 'review')),
    duration_minutes REAL NOT NULL CHECK(duration_minutes > 0 AND duration_minutes <= 1440),
    position INTEGER NOT NULL UNIQUE CHECK(typeof(position) = 'integer' AND position > 0),
    completed INTEGER NOT NULL DEFAULT 0 CHECK(completed IN (0, 1))
);

-- Plano gerado e seus itens; o progresso futuro não recalcula este registro.
CREATE TABLE IF NOT EXISTS study_plans (
    id INTEGER PRIMARY KEY,
    objective TEXT NOT NULL CHECK(length(trim(objective)) > 0),
    speed REAL NOT NULL CHECK(speed > 0),
    availability_json TEXT NOT NULL,
    unscheduled_ids_json TEXT NOT NULL DEFAULT '[]',
    ai_status TEXT NOT NULL DEFAULT 'unavailable' CHECK(ai_status IN ('available', 'unavailable')),
    ai_response_json TEXT,
    model TEXT,
    latency_ms REAL CHECK(latency_ms >= 0),
    input_tokens INTEGER CHECK(input_tokens >= 0),
    output_tokens INTEGER CHECK(output_tokens >= 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS plan_items (
    plan_id INTEGER NOT NULL REFERENCES study_plans(id),
    activity_id INTEGER NOT NULL REFERENCES activities(id),
    planned_date TEXT NOT NULL,
    planned_minutes REAL NOT NULL CHECK(planned_minutes > 0),
    PRIMARY KEY (plan_id, activity_id)
);

-- INT, em vez de INTEGER PRIMARY KEY, exige um dia explícito até na inserção.
CREATE TABLE IF NOT EXISTS weekly_availability (
    weekday INT PRIMARY KEY NOT NULL CHECK(typeof(weekday) = 'integer' AND weekday BETWEEN 0 AND 6),
    minutes REAL NOT NULL CHECK(minutes BETWEEN 0 AND 1440)
);

CREATE TABLE IF NOT EXISTS availability_exceptions (
    date TEXT PRIMARY KEY NOT NULL CHECK(
        date BETWEEN '0001-01-01' AND '9999-12-31' AND date(date, '+0 days') IS date
    ),
    minutes REAL NOT NULL CHECK(minutes BETWEEN 0 AND 1440)
);

COMMIT;
