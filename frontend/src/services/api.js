// frontend/src/services/api.js
// URLs configurables via variables d'environnement Vite
const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:4000/api";
const RAG_URL     = import.meta.env.VITE_RAG_URL     || "http://localhost:8000";

// ========== ÉTUDIANT ==========
export async function declareStage(data) {
  const res = await fetch(`${BACKEND_URL}/stages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.message || json.error || "Erreur déclaration");
  return json;
}

export async function getStudentStagesByEmail(email) {
  const res = await fetch(`${BACKEND_URL}/stages?email=${encodeURIComponent(email)}`);
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.message || "Erreur récupération stages");
  return json.stages || [];
}

// ========== ADMIN ==========
export async function getAllStages() {
  const res = await fetch(`${BACKEND_URL}/stages`);
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.message || "Erreur chargement stages");
  return json.stages || [];
}

export async function validateStage(id) {
  const res = await fetch(`${BACKEND_URL}/stages/${id}/validate`, { method: "PUT" });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.message || "Erreur validation");
  return json;
}

export async function refuseStage(id) {
  const res = await fetch(`${BACKEND_URL}/stages/${id}/refuse`, { method: "PUT" });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.message || "Erreur refus");
  return json;
}

// ========== RAG CHATBOT ==========
export async function askRAG(question, top_k = 3) {
  const res = await fetch(`${RAG_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, top_k }),
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.detail || "Erreur RAG");
  return json; // { question, answer, sources }
}

export async function searchRAG(query, top_k = 3) {
  const res = await fetch(`${RAG_URL}/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, top_k }),
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.detail || "Erreur recherche RAG");
  return json;
}

export async function ingestDocument(text, doc_id = null) {
  const body = { text };
  if (doc_id) body.doc_id = doc_id;
  const res = await fetch(`${RAG_URL}/ingest`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.detail || "Erreur ingestion");
  return json;
}
