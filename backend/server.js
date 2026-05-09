import dotenv from "dotenv";
dotenv.config();

import express from "express";
import cors from "cors";
import stagesRoutes from "./src/routes/stages.js";
import usersRoutes from "./src/routes/users.js";

const app = express();
app.use(cors());
app.use(express.json());

// Routes métier
app.use("/api/stages", stagesRoutes);
app.use("/api/users", usersRoutes);

// Healthcheck
app.get("/health", (req, res) =>
  res.json({ ok: true, service: "backend", env: process.env.NODE_ENV || "production" })
);
app.get("/", (req, res) =>
  res.json({ ok: true, service: "backend" })
);

const PORT = process.env.PORT || 4000;
app.listen(PORT, "0.0.0.0", () => {
  console.log(`Backend Node.js listening on port ${PORT}`);
});
