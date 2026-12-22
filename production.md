# Mise en production sur Debian 13

Ce document décrit l'installation de l'API KerOfis sur un serveur **Debian 13 (trixie)**, avec nginx en frontal.

```
Internet ──HTTPS──> nginx :443 ──HTTP──> Uvicorn 127.0.0.1:8000 ──lecture──> data/kerofis.db
```

- nginx reçoit les requêtes et gère le HTTPS.
- Uvicorn exécute l'application, en service systemd, et n'écoute qu'en local.
- La base SQLite est générée sur le serveur à partir du CSV le plus récent de `data/csv/`.

Dans la suite, remplacer `api.example.org` par le vrai nom de domaine, qui doit déjà pointer vers le serveur.

## 1. Paquets système

```bash
sudo apt update
```

```bash
sudo apt install git python3 python3-venv nginx certbot python3-certbot-nginx
```


## 2. Application

```bash
sudo git clone https://github.com/osm-bzh/api-kerofis.git /opt/api-kerofis
```

```bash
sudo python3 -m venv /opt/api-kerofis/.venv
```

Les dépendances s'installent dans cet environnement virtuel : Debian refuse `pip install` sur le Python du système.

```bash
sudo /opt/api-kerofis/.venv/bin/pip install -r /opt/api-kerofis/requirements.txt
```

```bash
sudo /opt/api-kerofis/.venv/bin/python /opt/api-kerofis/scripts/load_csv_into_db.py
```

## 3. Service systemd

Créer le fichier `sudo nano /etc/systemd/system/api-kerofis.service` :

```ini
[Unit]
Description=API KerOfis
After=network.target

[Service]
DynamicUser=yes
WorkingDirectory=/opt/api-kerofis
ExecStart=/opt/api-kerofis/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2 --proxy-headers
Restart=on-failure
ProtectSystem=strict
ProtectHome=yes
NoNewPrivileges=yes

[Install]
WantedBy=multi-user.target
```

Le service tourne avec un utilisateur temporaire sans droits, qui ne fait que lire le code et la base. Ne pas utiliser `--reload` ni `--debug-sql` en production.

```bash
sudo systemctl daemon-reload
```

```bash
sudo systemctl enable --now api-kerofis
```

Vérifier que l'application répond en local :

```bash
curl http://127.0.0.1:8000/api-kerofis/infos/
```

## 4. nginx

Créer le fichier `/etc/nginx/sites-available/api-kerofis` :

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name api.example.org;

    # compression des réponses (la liste des communes est volumineuse)
    gzip_types application/json;

    # CORS
    add_header Access-Control-Allow-Origin "*" always;

    location /kerofis/ {
        # pas de "/" après le port : le préfixe /api-kerofis/ est transmis tel quel
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/api-kerofis /etc/nginx/sites-enabled/
```

```bash
sudo nginx -t && sudo systemctl reload nginx
```

### CORS (facultatif)

L'application ne configure pas CORS : une page web hébergée sur un autre domaine ne peut pas appeler l'API. Pour l'autoriser, ajouter dans le bloc `location` :

```nginx
        add_header Access-Control-Allow-Origin "*" always;
```


## Vérification

Ouvrir dans un navigateur :

- `https://api.example.org/kerofis/infos/`
- `https://api.example.org/kerofis/docs/`



## En cas de problème

```bash
sudo systemctl status api-kerofis
```

```bash
sudo journalctl -u api-kerofis -n 100
```

```bash
sudo tail -n 50 /var/log/nginx/error.log
```

Une erreur 502 renvoyée par nginx signifie en général que le service `api-kerofis` ne tourne pas. Une erreur 503 avec « Database unavailable » signifie que la base n'a pas pu être lue : relancer le script de chargement.
