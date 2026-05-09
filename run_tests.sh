#!/usr/bin/env bash
# ============================================================
# run_tests.sh — Lance les tests automatisés en Docker Compose
# Usage : ./run_tests.sh [--keep]
# ============================================================
set -euo pipefail

COMPOSE="docker compose -f docker-compose.test.yml"
REPORTS_DIR="./reports"
KEEP_UP=false

[[ "${1:-}" == "--keep" ]] && KEEP_UP=true

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

log()  { echo -e "${CYAN}[$(date +%H:%M:%S)]${NC} $*"; }
ok()   { echo -e "${GREEN}✅ $*${NC}"; }
fail() { echo -e "${RED}❌ $*${NC}"; }
warn() { echo -e "${YELLOW}⚠️  $*${NC}"; }

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║   STAGE DECLARATION APP — Tests Automatisés Devoir 8 ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════╝${NC}"
echo ""

# 1. Préparation
mkdir -p "$REPORTS_DIR"
log "Nettoyage des conteneurs de test précédents..."
$COMPOSE down --remove-orphans 2>/dev/null || true

# 2. Build
log "Construction des images Docker..."
$COMPOSE build --no-cache
ok "Images construites."

# 3. Démarrage des services (sans le conteneur tests)
log "Démarrage de Redis, MySQL, Backend et API RAG..."
$COMPOSE up -d redis mysql backend api

# 4. Attente santé API
log "Attente que l'API RAG soit prête (max 120s)..."
MAX=120; ELAPSED=0
until $COMPOSE exec -T api curl -sf http://localhost:8000/health > /dev/null 2>&1; do
    sleep 3; ELAPSED=$((ELAPSED+3))
    if [ $ELAPSED -ge $MAX ]; then
        fail "Timeout : l'API RAG n'est pas démarrée après ${MAX}s"
        $COMPOSE logs api | tail -30
        $COMPOSE down; exit 1
    fi
    echo -n "."
done
echo ""; ok "API RAG prête."

# 5. Attente santé Backend
log "Attente que le Backend Node.js soit prêt..."
ELAPSED=0
until $COMPOSE exec -T backend wget -qO- http://localhost:4000/health > /dev/null 2>&1; do
    sleep 3; ELAPSED=$((ELAPSED+3))
    if [ $ELAPSED -ge 60 ]; then
        warn "Backend non disponible — les tests d'intégration seront partiels."
        break
    fi
    echo -n "."
done
echo ""

# 6. Lancement des tests
log "Lancement de la suite de tests pytest..."
echo ""
$COMPOSE run --rm tests || TEST_EXIT=$?

# 7. Rapport
echo ""
echo -e "${CYAN}══════════════════ RAPPORT ══════════════════${NC}"
if [ -f "$REPORTS_DIR/test-output.log" ]; then
    tail -30 "$REPORTS_DIR/test-output.log"
fi

if [ -f "$REPORTS_DIR/test-results.xml" ]; then
    ok "Rapport JUnit XML : $REPORTS_DIR/test-results.xml"
fi

# 8. Nettoyage
if [ "$KEEP_UP" = false ]; then
    log "Arrêt des conteneurs..."
    $COMPOSE down
fi

EXIT_CODE=${TEST_EXIT:-0}
if [ $EXIT_CODE -eq 0 ]; then
    ok "Tous les tests sont passés."
else
    fail "Des tests ont échoué (exit code $EXIT_CODE)."
fi
echo ""
exit $EXIT_CODE
