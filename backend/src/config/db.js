import mysql from "mysql2/promise";
import dotenv from "dotenv";

dotenv.config();

const db = mysql.createPool({
  host:     process.env.DB_HOST     || "mysql",
  port:     parseInt(process.env.DB_PORT || "3306"),
  user:     process.env.DB_USER     || "stage_user",
  password: process.env.DB_PASSWORD || "stage_pass",
  database: process.env.DB_DATABASE || "stage_db",
  waitForConnections: true,
  connectionLimit: 10,
  queueLimit: 0,
});

db.getConnection()
  .then((conn) => {
    console.log("✅ Connecté à MySQL !");
    conn.release();
  })
  .catch((err) => {
    console.error("❌ Erreur connexion MySQL :", err.message);
    // Ne pas exit(1) en prod — le pool retentera
  });

export default db;
