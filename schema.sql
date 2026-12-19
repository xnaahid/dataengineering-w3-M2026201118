-- Fitnes Klub Ulduz Sxemi (DuckDB DDL)
-- Tələbə: Nahid Xaliqverdizadə | ID: M2026201118 | Qrup: M656a

DROP TABLE IF EXISTS fact_visits;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_member;
DROP TABLE IF EXISTS dim_workout;
DROP TABLE IF EXISTS dim_branch;

-- 1. Tarix ölçüsü (dim_date)
CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,
    full_date    DATE NOT NULL UNIQUE,
    year         INTEGER NOT NULL,
    quarter      INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month        INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name   VARCHAR NOT NULL,
    day          INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week  INTEGER NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),
    is_weekend   BOOLEAN NOT NULL
);

-- 2. Üzv ölçüsü (SCD Type 2 dəstəyi ilə)
CREATE TABLE dim_member (
    member_sk    INTEGER PRIMARY KEY,
    person_id    INTEGER NOT NULL,
    name         VARCHAR NOT NULL,
    branch       VARCHAR NOT NULL,
    plan         VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from   DATE NOT NULL,
    valid_to     DATE NOT NULL,
    is_current   BOOLEAN NOT NULL,
    CHECK (valid_from <= valid_to)
);

-- 3. Məşq ölçüsü
CREATE TABLE dim_workout (
    workout_sk   INTEGER PRIMARY KEY,
    item_id      INTEGER NOT NULL UNIQUE,
    title        VARCHAR NOT NULL,
    category     VARCHAR NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price        DECIMAL(10, 2) NOT NULL CHECK (price > 0)
);

-- 4. Filial ölçüsü
CREATE TABLE dim_branch (
    branch_sk    INTEGER PRIMARY KEY,
    branch_name  VARCHAR NOT NULL UNIQUE
);

-- 5. Ziyarətlər fakt cədvəli
CREATE TABLE fact_visits (
    visit_id     INTEGER PRIMARY KEY,
    date_key     INTEGER NOT NULL REFERENCES dim_date(date_key),
    member_sk    INTEGER NOT NULL REFERENCES dim_member(member_sk),
    workout_sk   INTEGER NOT NULL REFERENCES dim_workout(workout_sk),
    branch_sk    INTEGER NOT NULL REFERENCES dim_branch(branch_sk),
    quantity     INTEGER NOT NULL CHECK (quantity > 0),
    unit_price   DECIMAL(10, 2) NOT NULL CHECK (unit_price > 0),
    revenue      DECIMAL(12, 2) NOT NULL CHECK (revenue > 0)
);
