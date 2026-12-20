# YouExpress API

API de gestion des colis (FastAPI, SQLAlchemy, PostgreSQL). Swagger UI :
`http://localhost:8000/docs`.

## 1. Démarrer vLLM sur Vast.ai par SSH

Le chatbot utilise l'API Chat Completions compatible OpenAI de vLLM. L'adapter
LoRA est servi sous le nom `youexpress-lora`.

### Ajouter une clé SSH Vast

Dans PowerShell, créer une clé si tu n'en as pas déjà une :

```powershell
ssh-keygen -t ed25519 -C "youexpress-vast"
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub
```

Ajouter la clé publique (`.pub`) à ton compte Vast, démarrer une instance Linux
avec GPU/CUDA, puis récupérer l'IP et le port SSH via **Connect** dans l'interface
Vast. Ne partage jamais la clé privée `id_ed25519`.

Connexion (remplacer les valeurs par celles affichées par Vast) :

```powershell
ssh -p <SSH_PORT> root@<SSH_HOST>
```

### Copier l'adapter sur l'instance

Depuis un autre terminal PowerShell local, copier les fichiers d'inférence LoRA
(pas les dossiers `checkpoint-*`) :

```powershell
ssh -p <SSH_PORT> root@<SSH_HOST> "mkdir -p /workspace/youexpress-lora"
scp -P <SSH_PORT> `
  .\model_ia\lora\adapter_config.json `
  .\model_ia\lora\adapter_model.safetensors `
  .\model_ia\lora\tokenizer.json `
  .\model_ia\lora\tokenizer_config.json `
  .\model_ia\lora\chat_template.jinja `
  root@<SSH_HOST>:/workspace/youexpress-lora/
```

Sur l'instance, installe vLLM dans un environnement CUDA compatible (ou choisis
un template Vast préinstallé avec vLLM) :

```bash
python -m pip install vllm
```

Lancer vLLM dans le terminal SSH de l'instance. Utilise une clé API privée et
garde le serveur lié à `127.0.0.1` : il ne sera joignable que depuis le tunnel
SSH.

```bash
read -s VLLM_API_KEY
export VLLM_API_KEY
vllm serve Qwen/Qwen2.5-1.5B-Instruct \
  --host 127.0.0.1 \
  --port 8001 \
  --enable-lora \
  --lora-modules youexpress-lora=/workspace/youexpress-lora \
  --max-lora-rank 8 \
  --dtype auto
```

vLLM lit la clé depuis la variable `VLLM_API_KEY`; elle n'est pas nécessaire
dans la ligne de commande.

Laisse cette commande tourner. Vast connecte généralement le SSH dans `tmux`;
tu peux détacher le terminal avec `Ctrl+B`, puis `D`. Pour vérifier sur
l'instance, utilise un autre terminal SSH :

```bash
curl -H "Authorization: Bearer $VLLM_API_KEY" \
  http://127.0.0.1:8001/v1/models
```

La réponse doit lister `youexpress-lora`.

### Ouvrir le tunnel SSH depuis Windows

Dans un terminal PowerShell local séparé, laisse cette commande ouverte :

```powershell
ssh -N -p <SSH_PORT> -L 127.0.0.1:8001:127.0.0.1:8001 root@<SSH_HOST>
```

Le port vLLM n'a pas besoin d'être exposé publiquement dans Vast; les appels
passent par le tunnel SSH.

## 2. Connecter YouExpress au serveur

Dans `.env` à la racine du projet, configure :

```env
CHATBOT_API_URL=http://host.docker.internal:8001/v1/chat/completions
CHATBOT_API_KEY=la_meme_cle_que_VLLM_API_KEY
CHATBOT_MODEL=youexpress-lora
CHATBOT_TIMEOUT_SECONDS=120
CHATBOT_MAX_NEW_TOKENS=256
```

Garde `.env` local et ne mets pas la clé dans Git. Puis, depuis la racine du
projet :

```powershell
docker compose up --build -d
```

`host.docker.internal` permet au conteneur FastAPI de joindre le tunnel ouvert
sur Windows. Si tu lances FastAPI directement depuis le venv Windows plutôt que
Docker, utilise `http://127.0.0.1:8001/v1/chat/completions` comme URL.

## 3. Tester dans Swagger

Ouvre `http://localhost:8000/docs`, puis **POST `/chatbot/chat` → Try it out** :

```json
{
  "message": "Que signifie le statut EN_TRANSIT ?"
}
```

Les autres endpoints sont aussi testables dans `/docs`. Pour un parcours colis :
crée d'abord une zone, un client expéditeur, un destinataire et un livreur;
crée ensuite le colis, affecte-le avec `PUT /colis/{colis_id}/affectation`,
modifie son statut et consulte `GET /historique-statuts`.

Si le chatbot retourne `503`, vérifie que l'instance Vast est active, que la
commande vLLM tourne, que le tunnel SSH reste ouvert, que `CHATBOT_MODEL` vaut
exactement `youexpress-lora` et que la clé de `.env` correspond à `VLLM_API_KEY`.

## Tests

Les tests utilisent une base SQLite temporaire et simulent vLLM via HTTPX; aucun
GPU ou compte Vast n'est nécessaire :

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Références : [Vast SSH](https://docs.vast.ai/guides/instances/connect/ssh),
[vLLM LoRA](https://docs.vllm.ai/en/stable/features/lora/) et
[vLLM OpenAI-compatible server](https://docs.vllm.ai/en/stable/serving/online_serving/openai_compatible_server/).