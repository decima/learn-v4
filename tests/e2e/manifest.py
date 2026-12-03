"""Authoritative opaque-box test manifest for the learn-v4 Hugo migration."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


# ---------------------------------------------------------------------------
# 110 Expected Routes (grouped by section)
# ---------------------------------------------------------------------------

ROOT_AND_SUPPORT_ROUTES: tuple[str, ...] = (
    "/",
    "/license/",
    "/about/",
    "/about/contact/",
    "/about/teamwork/",
    "/guide/welcome_fr/",
    "/guide/install_php_fr/",
    "/guide/install_node_fr/",
    "/guide/ssh_fr/",
    "/guide/traefik_fr/",
)

FORMATIONS_ROUTES: tuple[str, ...] = (
    "/formations/",
    "/formations/CCI/",
    "/formations/CCI/2/",
    "/formations/CCI/2/data-structures/",
    "/formations/CCI/2/databases/",
    "/formations/CCI/3/",
)

# Routes where Hugo directory casing might be CCI or cci depending on content dir
FORMATIONS_CANONICAL_PAIRS: dict[str, tuple[str, ...]] = {
    "/formations/CCI/": ("/formations/CCI/", "/formations/cci/"),
    "/formations/CCI/2/": ("/formations/CCI/2/", "/formations/cci/2/"),
    "/formations/CCI/2/data-structures/": (
        "/formations/CCI/2/data-structures/",
        "/formations/cci/2/data-structures/",
    ),
    "/formations/CCI/2/databases/": (
        "/formations/CCI/2/databases/",
        "/formations/cci/2/databases/",
    ),
    "/formations/CCI/3/": ("/formations/CCI/3/", "/formations/cci/3/"),
}

COURSES_INDEX_ROUTES: tuple[str, ...] = ("/courses/",)

FR_DATA_STRUCT_ROUTES: tuple[str, ...] = (
    "/courses/fr-data-struct/",
    "/courses/fr-data-struct/presentation_datastruct/",
    "/courses/fr-data-struct/1_data_types/",
    "/courses/fr-data-struct/2_formats/",
    "/courses/fr-data-struct/3_list_trees_graphs/",
    "/courses/fr-data-struct/exercices/1_tp_data_types/",
    "/courses/fr-data-struct/exercices/2_tp_formats/",
    "/courses/fr-data-struct/exercices/3_tp_list_trees_graphs/",
    "/courses/fr-data-struct/exercices/eval_fr_data_struct/",
    "/courses/fr-data-struct/polycopie-structures-de-donnees/",
)

FR_DATABASES_ROUTES: tuple[str, ...] = (
    "/courses/fr-databases/",
    "/courses/fr-databases/presentation_databases/",
    "/courses/fr-databases/postgresql/",
    "/courses/fr-databases/redis/",
    "/courses/fr-databases/mongodb/",
    "/courses/fr-databases/elasticsearch/",
    "/courses/fr-databases/neo4j/",
    "/courses/fr-databases/conclusion/",
    "/courses/fr-databases/exercices/1_tp_postgresql/",
    "/courses/fr-databases/exercices/2_tp_redis/",
    "/courses/fr-databases/exercices/3_tp_mongodb/",
    "/courses/fr-databases/exercices/4_tp_elasticsearch/",
    "/courses/fr-databases/exercices/5_tp_neo4j/",
    "/courses/fr-databases/evaluation/",
    "/courses/fr-databases/polycopie-bases-de-donnees/",
)

FR_SYMFONY_ROUTES: tuple[str, ...] = (
    "/courses/fr-symfony/",
    "/courses/fr-symfony/presentation_symfony/",
    "/courses/fr-symfony/1-php/",
    "/courses/fr-symfony/2-composer/",
    "/courses/fr-symfony/3-http/",
    "/courses/fr-symfony/4-http-foundation/",
    "/courses/fr-symfony/5-annotations-et-attributs/",
    "/courses/fr-symfony/6-doctrine/",
    "/courses/fr-symfony/7-twig/",
    "/courses/fr-symfony/8-symfony/",
    "/courses/fr-symfony/evaluation/",
    "/courses/fr-symfony/tp/todolist/",
    "/courses/fr-symfony/tp/tp2/",
    "/courses/fr-symfony/tp/tp2/part1/",
    "/courses/fr-symfony/tp/tp2/part2/",
    "/courses/fr-symfony/tp/tp2/part3/",
    "/courses/fr-symfony/tp/tp3/",
    "/courses/fr-symfony/tp/tp3/1/",
    "/courses/fr-symfony/tp/tp3/2/",
    "/courses/fr-symfony/tp/tp3/3/",
    "/courses/fr-symfony/tp/tp3/4/",
    "/courses/fr-symfony/tp/tp3/5/",
    "/courses/fr-symfony/tp/tp3/6/",
    "/courses/fr-symfony/tp/tp3/7/",
    "/courses/fr-symfony/tp/tp3/8/",
    "/courses/fr-symfony/tp/tp3/9/",
)

FR_POO_ROUTES: tuple[str, ...] = (
    "/courses/fr-poo/",
    "/courses/fr-poo/observer/",
)

FR_PHP_ROUTES: tuple[str, ...] = (
    "/courses/fr-php/",
    "/courses/fr-php/0-intro/",
    "/courses/fr-php/1-install/",
    "/courses/fr-php/2-fondamentals/",
    "/courses/fr-php/3-types/",
    "/courses/fr-php/4-variables/",
    "/courses/fr-php/5-operations/",
    "/courses/fr-php/6-structures/",
    "/courses/fr-php/7-fonctions/",
    "/courses/fr-php/8-fonctions-standards/",
    "/courses/fr-php/exercices/tp1/",
    "/courses/fr-php/exercices/tp2/",
    "/courses/fr-php/exercices/tp3/",
)

FR_DOCKER_ROUTES: tuple[str, ...] = (
    "/courses/fr-docker/",
    "/courses/fr-docker/1-presentation/",
    "/courses/fr-docker/2-images-et-containers/",
    "/courses/fr-docker/3-dockerfile/",
    "/courses/fr-docker/4-orchestration/",
    "/courses/fr-docker/exercices/1-definitions/",
    "/courses/fr-docker/exercices/2-lancer-applications/",
    "/courses/fr-docker/exercices/3-creation-image/",
    "/courses/fr-docker/exercices/4-docker-compose/",
    "/courses/fr-docker/evaluations/1-cheatsheet/",
    "/courses/fr-docker/evaluations/2-application-fullstack/",
)

FR_LINUX_ROUTES: tuple[str, ...] = (
    "/courses/fr-linux/",
    "/courses/fr-linux/1-intro-systemes/",
    "/courses/fr-linux/2-commandes/",
    "/courses/fr-linux/3-dossiers/",
    "/courses/fr-linux/exercices/1-tp-linux/",
    "/courses/fr-linux/exercices/2-tp-linux/",
    "/courses/fr-linux/exercices/3-tp-linux/",
)

FR_LINUX_AVANCE_ROUTES: tuple[str, ...] = (
    "/courses/fr-linux-avance/",
    "/courses/fr-linux-avance/1-presentation/",
    "/courses/fr-linux-avance/2-rappel-os-linux/",
    "/courses/fr-linux-avance/3-monitoring/",
    "/courses/fr-linux-avance/4-tests-de-charge/",
    "/courses/fr-linux-avance/5-collecte-logs/",
    "/courses/fr-linux-avance/6-crontab-et-boot/",
    "/courses/fr-linux-avance/exercices/1-grafana/",
    "/courses/fr-linux-avance/exercices/2-tests-de-charge/",
    "/courses/fr-linux-avance/exercices/3-manipulation-logs/",
    "/courses/fr-linux-avance/exercices/4-crontab-fstab/",
)

FR_GIT_ROUTES: tuple[str, ...] = (
    "/courses/fr-git/",
    "/courses/fr-git/1-git/",
    "/courses/fr-git/exercices/1-tp-git/",
)

FR_ARCHITECTURE_ROUTES: tuple[str, ...] = (
    "/courses/fr-architecture/",
    "/courses/fr-architecture/1-materiel/",
    "/courses/fr-architecture/2-os/",
    "/courses/fr-architecture/3-commandes/",
    "/courses/fr-architecture/4-dossiers/",
    "/courses/fr-architecture/exercices/1-tp-architecture/",
    "/courses/fr-architecture/exercices/2-tp-architecture/",
    "/courses/fr-architecture/evaluation/",
)

ARCHIVES_ROUTES: tuple[str, ...] = (
    "/courses/archives/docker-old/",
    "/courses/archives/docker-old/1-installation/",
    "/courses/archives/docker-old/2-tp-docker/",
    "/courses/archives/docker-old/3-tp-docker-compose/",
    "/courses/archives/influxdb/",
    "/courses/archives/influxdb/cours-influxdb/",
    "/courses/archives/influxdb/tp-influxdb/",
    "/courses/archives/eval-titanic/",
)

ALL_EXPECTED_ROUTES: tuple[str, ...] = (
    ROOT_AND_SUPPORT_ROUTES
    + FORMATIONS_ROUTES
    + COURSES_INDEX_ROUTES
    + FR_DATA_STRUCT_ROUTES
    + FR_DATABASES_ROUTES
    + FR_PHP_ROUTES
    + FR_SYMFONY_ROUTES
    + FR_POO_ROUTES
    + FR_DOCKER_ROUTES
    + FR_LINUX_ROUTES
    + FR_LINUX_AVANCE_ROUTES
    + FR_GIT_ROUTES
    + FR_ARCHITECTURE_ROUTES
    + ARCHIVES_ROUTES
)

# ---------------------------------------------------------------------------
# Slide Gate: Exactly 20 slide decks vs 90 non-slide routes
# ---------------------------------------------------------------------------

SLIDE_DECK_ROUTES: tuple[str, ...] = (
    # fr-data-struct (4)
    "/courses/fr-data-struct/presentation_datastruct/",
    "/courses/fr-data-struct/1_data_types/",
    "/courses/fr-data-struct/2_formats/",
    "/courses/fr-data-struct/3_list_trees_graphs/",
    # fr-databases (7)
    "/courses/fr-databases/presentation_databases/",
    "/courses/fr-databases/postgresql/",
    "/courses/fr-databases/redis/",
    "/courses/fr-databases/mongodb/",
    "/courses/fr-databases/elasticsearch/",
    "/courses/fr-databases/neo4j/",
    "/courses/fr-databases/conclusion/",
    # fr-symfony (9)
    "/courses/fr-symfony/presentation_symfony/",
    "/courses/fr-symfony/1-php/",
    "/courses/fr-symfony/2-composer/",
    "/courses/fr-symfony/3-http/",
    "/courses/fr-symfony/4-http-foundation/",
    "/courses/fr-symfony/5-annotations-et-attributs/",
    "/courses/fr-symfony/6-doctrine/",
    "/courses/fr-symfony/7-twig/",
    "/courses/fr-symfony/8-symfony/",
)

SLIDE_DECK_SET: frozenset[str] = frozenset(SLIDE_DECK_ROUTES)
NON_SLIDE_ROUTES: tuple[str, ...] = tuple(
    r for r in ALL_EXPECTED_ROUTES if r not in SLIDE_DECK_SET
)

# Priority slide decks that must have >= 3 slides and cover projection parity
PRIORITY_SLIDE_DECKS: tuple[str, ...] = (
    "/courses/fr-data-struct/presentation_datastruct/",
    "/courses/fr-data-struct/1_data_types/",
    "/courses/fr-data-struct/2_formats/",
    "/courses/fr-data-struct/3_list_trees_graphs/",
    "/courses/fr-databases/presentation_databases/",
    "/courses/fr-databases/postgresql/",
    "/courses/fr-databases/redis/",
    "/courses/fr-databases/mongodb/",
    "/courses/fr-databases/elasticsearch/",
    "/courses/fr-databases/neo4j/",
    "/courses/fr-databases/conclusion/",
)

POLYCOPIE_ROUTES: tuple[str, ...] = (
    "/courses/fr-data-struct/polycopie-structures-de-donnees/",
    "/courses/fr-databases/polycopie-bases-de-donnees/",
)

LANDSCAPE_SYLLABUS_ROUTES: tuple[str, ...] = (
    "/formations/CCI/2/data-structures/",
    "/formations/CCI/2/databases/",
)

PRINTABLE_COURSE_ROUTES: tuple[str, ...] = (
    "/courses/fr-databases/postgresql/",
    "/courses/fr-databases/exercices/1_tp_postgresql/",
    "/courses/fr-databases/exercices/3_tp_mongodb/",
    "/courses/fr-databases/evaluation/",
    "/courses/fr-databases/polycopie-bases-de-donnees/",
    "/courses/fr-data-struct/1_data_types/",
    "/courses/fr-data-struct/exercices/2_tp_formats/",
    "/courses/fr-data-struct/exercices/eval_fr_data_struct/",
    "/courses/fr-data-struct/polycopie-structures-de-donnees/",
    "/courses/fr-symfony/tp/todolist/",
    "/courses/fr-docker/3-dockerfile/",
    "/courses/archives/eval-titanic/",
)

# ---------------------------------------------------------------------------
# Static Resources, Assets, Course Media, PDFs & CSVs
# ---------------------------------------------------------------------------

RESOURCES_DATASTRUCT_FILES: tuple[str, ...] = (
    "/resources/datastruct/cake.jpeg",
    "/resources/datastruct/e5.csv",
    "/resources/datastruct/graph-ex5.png",
    "/resources/datastruct/landscape.svg",
    "/resources/datastruct/landscape_color_hint.svg",
    "/resources/datastruct/night.svg",
    "/resources/datastruct/rosace-hint.png",
    "/resources/datastruct/rosace.png",
    "/resources/datastruct/rosace.svg",
    "/resources/datastruct/scp101.png",
    "/resources/datastruct/scp101.txt",
    "/resources/datastruct/scp871.png",
    "/resources/datastruct/scp871.txt",
)

RESOURCES_DB_FILES: tuple[str, ...] = (
    "/resources/db/netflix-report.zip",
    "/resources/db/solarsystem.csv",
    "/resources/db/superheroes.json",
)

ALL_RESOURCES_FILES: tuple[str, ...] = RESOURCES_DATASTRUCT_FILES + RESOURCES_DB_FILES

ASSETS_FILES: tuple[str, ...] = (
    "/assets/avatar.png",
    "/assets/discord_join.svg",
    "/assets/license.svg",
    "/assets/qr/qr_1e82d7b6dc235d50.png",
    "/assets/qr/qr_ad907e863968a4f6.png",
    "/assets/qr/qr_def47ccd3241d1b6.png",
    "/assets/qr/qr_e68cf37fc4e8d351.png",
)

FR_DATABASES_IMAGES: tuple[str, ...] = (
    "/courses/fr-databases/images/conclusion_cover.jpg",
    "/courses/fr-databases/images/elasticsearch_cover.jpg",
    "/courses/fr-databases/images/inline_postgresql_1.svg",
    "/courses/fr-databases/images/inline_redis_1.svg",
    "/courses/fr-databases/images/mongodb_cover.jpg",
    "/courses/fr-databases/images/neo4j_cover.jpg",
    "/courses/fr-databases/images/pg_erd.svg",
    "/courses/fr-databases/images/postgresql_cover.jpg",
    "/courses/fr-databases/images/presentation_cover.jpg",
    "/courses/fr-databases/images/rankings.png",
    "/courses/fr-databases/images/redis_cover.jpg",
)

FR_DATA_STRUCT_IMAGES: tuple[str, ...] = (
    "/courses/fr-data-struct/images/analogic_numeric.png",
    "/courses/fr-data-struct/images/ascii_table.png",
    "/courses/fr-data-struct/images/bigO.png",
    "/courses/fr-data-struct/images/bitmap.png",
    "/courses/fr-data-struct/images/data_types_cover.jpg",
    "/courses/fr-data-struct/images/fifo.png",
    "/courses/fr-data-struct/images/formats_cover.jpg",
    "/courses/fr-data-struct/images/graph.png",
    "/courses/fr-data-struct/images/graph_with_directions.png",
    "/courses/fr-data-struct/images/graph_with_weights.png",
    "/courses/fr-data-struct/images/inline_2_formats_1.svg",
    "/courses/fr-data-struct/images/latex_maths.png",
    "/courses/fr-data-struct/images/latex_rendered.png",
    "/courses/fr-data-struct/images/lifo.png",
    "/courses/fr-data-struct/images/linkedlist.png",
    "/courses/fr-data-struct/images/nwirth.png",
    "/courses/fr-data-struct/images/presentation_cover.jpg",
    "/courses/fr-data-struct/images/tree.png",
    "/courses/fr-data-struct/images/tree_cover.jpg",
    "/courses/fr-data-struct/images/utf8_table.png",
    "/courses/fr-data-struct/images/utf8_wiki.png",
    "/courses/fr-data-struct/images/windows_table.png",
)

FR_SYMFONY_TP3_WIREFRAMES: tuple[str, ...] = (
    "/courses/fr-symfony/images/tp3/wf1.png",
    "/courses/fr-symfony/images/tp3/wf2.png",
    "/courses/fr-symfony/images/tp3/wf3.png",
    "/courses/fr-symfony/images/tp3/wf4.png",
    "/courses/fr-symfony/images/tp3/wf5.png",
    "/courses/fr-symfony/images/tp3/db.png",
    "/courses/fr-symfony/images/tp3/git.png",
    "/courses/fr-symfony/images/tp3/img.png",
)

STATIC_CHEATSHEET_PDFS: tuple[str, ...] = (
    "/courses/fr-git/images/github-git-cheat-sheet.pdf",
    "/courses/fr-linux/images/github-git-cheat-sheet.pdf",
)

EXTRA_STATIC_MEDIA: tuple[str, ...] = (
    "/about/serious-me.gif",
    "/guide/php-reaction.gif",
    "/courses/archives/influxdb/avocado-2020.csv",
    "/courses/archives/influxdb/images/influxdb.svg",
    "/courses/fr-linux/images/git-stages.png",
) + STATIC_CHEATSHEET_PDFS

NETFLIX_ZIP_ALLOWED_ENTRIES: frozenset[str] = frozenset(
    {"CONTENT_INTERACTION/ViewingActivity.csv"}
)

# ---------------------------------------------------------------------------
# Contact + Discord "The Corner" & Privacy / Hygiene Bans
# ---------------------------------------------------------------------------

DISCORD_INVITE_URL = "https://discord.gg/8uqQup6ZZ6"
DISCORD_TITLE_MARKER = "the Corner"
DISCORD_SVG_PATH = "/assets/discord_join.svg"
CONTACT_EMAIL = "henri@larget.fr"
CONTACT_72H_MARKER = "72h"
BANNED_PHONE = "06.81.79.05.20"
BANNED_EMAIL = "h.larget@gmail.com"
BANNED_PASSWORD_FRAGMENT = "****2K"
BANNED_LEGACY_HOST = "course.larget.fr"

# Regexes tested against rendered HTML (after stripping <script> and <style>)
# and raw HTML where appropriate.
BANNED_HTML_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"ZgotmplZ"), "Hugo ZgotmplZ sanitization failure"),
    (re.compile(r"%!s\(MISSING\)"), "Hugo printf format bug %!s(MISSING)"),
    (re.compile(r"(?:^|\n|<p[^>]*>)\s*:::\s*(?:\{|\w|<|$)", re.IGNORECASE | re.MULTILINE), "Raw Quarto fenced div :::"),
    (re.compile(r"\{\{[<%]"), "Unrendered Hugo shortcode {{< or {{%"),
    (re.compile(r"\{\.\s*(?:callout-|column|incremental|fragment|r-fit-text|btn)\b"), "Raw Pandoc attribute {.*}"),
    (re.compile(r'when-format\s*=|\\?"html\\?"\s*when-format|when-format\\?='), "Raw Quarto when-format attribute"),
    (re.compile(r"\{width\s*="), "Raw Pandoc {width=...} attribute"),
    (re.compile(r"\{fig-align\s*="), "Raw Pandoc {fig-align=...} attribute"),
    (re.compile(r"\{=(?:typst|html)\}"), "Raw Quarto {=typst}/{=html} block"),
    (re.compile(r"\$2\^7\s*=\s*128\$"), "Unrendered LaTeX $2^7 = 128$"),
    (re.compile(r"h\.larget@gmail\.com", re.IGNORECASE), "Leaked personal email h.larget@gmail.com"),
    (re.compile(r"06\.81\.79\.05\.20"), "Leaked personal mobile 06.81.79.05.20"),
    (re.compile(r"\*{4,}2K"), "Leaked partial password ****2K"),
    (re.compile(r"https?://course\.larget\.fr/"), "Legacy external URL course.larget.fr"),
)

# Dead Typst PDF filenames that must NOT appear as clickable hrefs
ALLOWED_PDF_FILENAMES: frozenset[str] = frozenset({"github-git-cheat-sheet.pdf"})

# ---------------------------------------------------------------------------
# Student-Facing UI Jargon & Decorative Filler-Label Bans
# (ORIGINAL_REQUEST.md Follow-ups 2026-11-29T22:47:30Z & 22:48:30Z)
# ---------------------------------------------------------------------------

# Checked on all rendered HTML outside <script>/<style>/<pre>
UI_GLOBAL_JARGON_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"@media\s+print", re.IGNORECASE), "Student-facing UI/content jargon '@media print'"),
    (re.compile(r"\bBespoke\.js\b", re.IGNORECASE), "Student-facing UI/content jargon 'Bespoke.js'"),
    (re.compile(r"\bDaisyUI\b", re.IGNORECASE), "Student-facing UI/content jargon 'DaisyUI'"),
    (re.compile(r"\bTailwind\s*CSS\b", re.IGNORECASE), "Student-facing UI/content jargon 'Tailwind CSS'"),
    (re.compile(r"\bReveal\.js\b", re.IGNORECASE), "Student-facing UI/content jargon 'Reveal.js'"),
    (
        re.compile(r"\bWeb\s*[·|•\-/]\s*PDF\b(?:\s*\([^)]*\))?\s*[·|•\-/]\s*Slides\b", re.IGNORECASE),
        "Decorative filler label 'Web · PDF · Slides'",
    ),
    (re.compile(r"\bPDF\s*\(\s*@media\s+print\s*\)", re.IGNORECASE), "Student-facing UI jargon 'PDF (@media print)'"),
    (re.compile(r"\bSlides\s+Bespoke(?:\.js)?\b", re.IGNORECASE), "Student-facing UI jargon 'Slides Bespoke'"),
)

# Checked on UI chrome/metadata/controls (<title>, <meta description>, <header>, <footer>,
# <nav>, <aside>, <button>, .action-bar, .hero-banner, .module-cards, .module-meta, .badge)
# across ALL pages, AND on full visible non-<pre> content of non-course pages
# (/, /courses/, /about/*, /guide/*, /formations/*, /license/, /404.html) — while
# allowing legitimate TOML teaching mentions like Hugo (hugo.toml) inside course prose.
UI_CHROME_STACK_JARGON_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = UI_GLOBAL_JARGON_PATTERNS + (
    (re.compile(r"\bTailwind\b", re.IGNORECASE), "Student-facing UI stack jargon 'Tailwind'"),
    (re.compile(r"\bHugo\b", re.IGNORECASE), "Student-facing UI stack jargon 'Hugo'"),
    (re.compile(r"\bTypst\b", re.IGNORECASE), "Student-facing UI stack jargon 'Typst'"),
)

# ---------------------------------------------------------------------------
# Course & Improvements Expectations (from improvements_to_do.md)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RouteContentSpec:
    required_any: tuple[tuple[str, ...], ...] = ()
    required_all: tuple[str, ...] = ()
    forbidden: tuple[str, ...] = ()


IMPROVEMENTS_SPECS: dict[str, RouteContentSpec] = {
    "/": RouteContentSpec(
        required_all=("Tous mes cours",),
        required_any=(
            ("fr-data-struct", "Structures de données"),
            ("fr-databases", "Bases de données"),
            ("fr-symfony", "Symfony"),
        ),
    ),
    "/about/": RouteContentSpec(
        required_all=("transmission", "serious-me.gif", "avatar.png"),
        forbidden=("{{< presentation", "{{< ad", "enseigner JQuery encore 2022"),
    ),
    "/about/contact/": RouteContentSpec(
        required_all=(
            DISCORD_INVITE_URL,
            "discord_join.svg",
            DISCORD_TITLE_MARKER,
            CONTACT_EMAIL,
            CONTACT_72H_MARKER,
        ),
        forbidden=(BANNED_PHONE,),
    ),
    "/about/teamwork/": RouteContentSpec(
        required_all=("3 personnes max", "GIT"),
        required_any=(("contact", "/about/contact"),),
    ),
    "/license/": RouteContentSpec(
        required_all=("BY-NC-SA", "license.svg"),
    ),
    "/guide/install_php_fr/": RouteContentSpec(
        required_all=("php8.5-sqlite3", "php-reaction.gif"),
    ),
    "/guide/traefik_fr/": RouteContentSpec(
        required_all=(r"\.php$", r"/\.ht"),
        forbidden=(BANNED_EMAIL, "traefik:v2.8.3", "containous/whoami", "PhpPgAdmin"),
    ),
    # fr-databases (F8)
    "/courses/fr-databases/postgresql/": RouteContentSpec(
        required_all=("CREATE TABLE", "NULLS LAST", "pg_erd.svg"),
        forbidden=("<!DOCTYPE svg", "<?xml"),
    ),
    "/courses/fr-databases/conclusion/": RouteContentSpec(
        required_all=("Measurement", "XSLT", "henri.run/r/OTc"),
        forbidden=("24 octobre 2023",),
    ),
    "/courses/fr-databases/exercices/1_tp_postgresql/": RouteContentSpec(
        required_all=("CREATE DATABASE", "NULLS LAST", "BBY", "localhost:5432"),
    ),
    "/courses/fr-databases/exercices/2_tp_redis/": RouteContentSpec(
        required_all=("durability", "combat", "ZINCRBY", "zRangeWithScores"),
        forbidden=(".qmd",),
    ),
    "/courses/fr-databases/exercices/3_tp_mongodb/": RouteContentSpec(
        required_all=(
            "authSource=admin",
            "localhost:8082",
            "customParseFormat",
            "DD/MM/YYYY",
            "releases/latest/download/steamdb.json",
            "price_usd",
            "www.mongodb.com/docs/drivers/node/current/",
        ),
        forbidden=(
            "leinstay/steamdb/raw/main/steamdb.json",
            "docs.mongodb.com/drivers/node/current/usage-examples/",
        ),
    ),
    "/courses/fr-databases/exercices/4_tp_elasticsearch/": RouteContentSpec(
        required_all=("embedder.henri.run", "8085"),
        forbidden=("18085",),
    ),
    "/courses/fr-databases/exercices/5_tp_neo4j/": RouteContentSpec(
        required_all=(":use lego", "db.schema.visualization()", "set_num"),
        forbidden=(BANNED_PASSWORD_FRAGMENT,),
    ),
    "/courses/fr-databases/evaluation/": RouteContentSpec(
        required_all=("netflix-report.zip", "Bonus", "Elasticsearch"),
        required_any=(("2 à 3 personnes", "3 personnes max", "teamwork"),),
    ),
    # fr-data-struct (F9)
    "/courses/fr-data-struct/1_data_types/": RouteContentSpec(
        required_all=("uint8", "rune", "Ages [5]int", "0.1 + 0.2"),
    ),
    "/courses/fr-data-struct/2_formats/": RouteContentSpec(
        required_all=("128", "application/json", "pyproject.toml", "hugo.toml", "ASCII"),
        forbidden=("$2^7 = 128$",),
    ),
    "/courses/fr-data-struct/3_list_trees_graphs/": RouteContentSpec(
        required_all=("binarySearch",),
    ),
    "/courses/fr-data-struct/exercices/2_tp_formats/": RouteContentSpec(
        required_all=("scp101.txt", "scp871.txt", "cake.jpeg"),
    ),
    "/courses/fr-data-struct/exercices/3_tp_list_trees_graphs/": RouteContentSpec(
        required_all=("<?php", "fgetcsv", "fclose($file);"),
    ),
    "/courses/fr-data-struct/exercices/eval_fr_data_struct/": RouteContentSpec(
        required_all=("XML", "bibl.remz.ca"),
    ),
    # fr-symfony (F11)
    "/courses/fr-symfony/1-php/": RouteContentSpec(
        required_all=("function addition", ": int"),
    ),
    "/courses/fr-symfony/4-http-foundation/": RouteContentSpec(
        required_all=("$_COOKIE",),
        forbidden=("$_COOKIES",),
    ),
    "/courses/fr-symfony/6-doctrine/": RouteContentSpec(
        required_all=("$this->likes->add($post)",),
        forbidden=("$this->likes->add(post)",),
    ),
    "/courses/fr-symfony/7-twig/": RouteContentSpec(
        required_all=("filter",),
    ),
    "/courses/fr-symfony/tp/todolist/": RouteContentSpec(
        required_all=("PDO", "htmlspecialchars", "POST"),
    ),
    "/courses/fr-symfony/tp/tp2/part1/": RouteContentSpec(
        forbidden=(BANNED_EMAIL, "notion.so"),
    ),
    "/courses/fr-symfony/tp/tp3/": RouteContentSpec(
        required_all=("wf1.png", "wf2.png", "wf3.png", "wf4.png", "wf5.png"),
    ),
    "/courses/fr-symfony/tp/tp3/1/": RouteContentSpec(
        forbidden=(BANNED_LEGACY_HOST,),
    ),
    "/courses/fr-symfony/tp/tp3/2/": RouteContentSpec(
        required_all=("erDiagram", "User", "Link", "Reaction"),
    ),
    # fr-poo (F12)
    "/courses/fr-poo/observer/": RouteContentSpec(
        required_all=("CreateNewsAboutPolitics", "self"),
        forbidden=("App\\App\\News",),
    ),
    # formations Qualiopi syllabi (F10)
    "/formations/CCI/2/data-structures/": RouteContentSpec(
        required_all=("14h00", "Jour 1", "Jour 2", "henri.run/r/0h5"),
    ),
    "/formations/CCI/2/databases/": RouteContentSpec(
        required_all=("21h00", "Jour 1", "Jour 2", "Jour 3", "henri.run/r/trQ", "henri.run/r/OTc"),
    ),
    # archives (F13)
    "/courses/archives/influxdb/tp-influxdb/": RouteContentSpec(
        required_all=("avocado-2020.csv",),
    ),
}

# ---------------------------------------------------------------------------
# Infrastructure & Decommission Invariants (F6, F14, F16)
# ---------------------------------------------------------------------------

TP_INFRA_FILE_COUNT = 164
TP_INFRA_PY_COUNT = 13
TP_INFRA_REQUIRED_PORT = "8085"
TP_INFRA_BANNED_PORT = "18085"

DECOMMISSION_REMOVED_FILES: tuple[str, ...] = (
    "_quarto.yml",
    "styles.scss",
    "slides.scss",
)
DECOMMISSION_REMOVED_DIRS: tuple[str, ...] = ("_typst",)


def route_candidates(route: str) -> tuple[str, ...]:
    """Return canonical route and acceptable lowercase/CCI casing variants."""
    if route in FORMATIONS_CANONICAL_PAIRS:
        return FORMATIONS_CANONICAL_PAIRS[route]
    if "/formations/CCI" in route:
        return (route, route.replace("/formations/CCI", "/formations/cci"))
    if "/formations/cci" in route:
        return (route.replace("/formations/cci", "/formations/CCI"), route)
    return (route,)


def resolve_route_in_public(public_dir, route: str):
    """Locate the index.html Path in public_dir for a route (with CCI casing fallback)."""
    for cand in route_candidates(route):
        rel = cand.strip("/")
        p = public_dir / "index.html" if not rel else public_dir / rel / "index.html"
        if p.is_file():
            return p, cand
    return None, route


def iter_all_static_asset_paths() -> Iterable[str]:
    yield from ALL_RESOURCES_FILES
    yield from ASSETS_FILES
    yield from FR_DATABASES_IMAGES
    yield from FR_DATA_STRUCT_IMAGES
    yield from FR_SYMFONY_TP3_WIREFRAMES
    yield from EXTRA_STATIC_MEDIA
