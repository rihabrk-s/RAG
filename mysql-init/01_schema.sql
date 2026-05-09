-- Schéma de la base de données pour la plateforme de déclaration de stages
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    role ENUM('etudiant', 'admin') DEFAULT 'etudiant',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_etudiant INT NOT NULL,
    entreprise VARCHAR(255) NOT NULL,
    sujet TEXT,
    date_debut DATE,
    date_fin DATE,
    statut ENUM('en_attente', 'valide', 'refuse') DEFAULT 'en_attente',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_etudiant) REFERENCES users(id) ON DELETE CASCADE
);

-- Données de démonstration
INSERT INTO users (nom, email, role) VALUES
    ('Admin Système', 'admin@ecole.ma', 'admin')
ON DUPLICATE KEY UPDATE nom=nom;
