# MongoDB collections (database: smart_parking)

| Collection | Content |
|---|---|
| users | nom, prenom, email, num_telephone, id_tag, etat |
| vehicules | matricule, user_id, marque, modele, couleur |
| tags | id_tag, user_id, etat |
| access_logs | timestamp, id_tag, nom, matricule, type, statut |
| alertes | timestamp, message, niveau, statut |
