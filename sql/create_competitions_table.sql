CREATE TABLE IF NOT EXISTS competition (
    "competition_id" INTEGER,
    "season_id" INTEGER,
    "country_name" TEXT,
    "competition_name" TEXT,
    "competition_gender" TEXT,
    "competition_youth" INTEGER,
    "competition_international" INTEGER,
    "season_name" TEXT,
    "match_updated" TIMESTAMP,
    "match_updated_360" TIMESTAMP,
    "match_available_360" TIMESTAMP,
    "match_available" TIMESTAMP
);