# Learning Log

A Django web application for tracking topics you are learning about and keeping entries for each topic.

## Local development

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Deploy to Render

1. Push this repository to GitHub.
2. Go to [Render](https://render.com/) and create a new account if needed.
3. Click **New +** → **Blueprint** and connect your GitHub repository.
4. Render will read `render.yaml` and create:
   - A free Python web service
   - A free PostgreSQL database
5. After creation, go to the web service **Settings** → **Environment**.
6. Replace `REPLACE_ME_WITH_RENDER_DOMAIN` in `DJANGO_ALLOWED_HOSTS` with your actual Render domain, e.g. `learning-log-xxx.onrender.com`.
7. Render will automatically deploy. On first deploy it runs migrations and collects static files.
8. Create a superuser via Render's shell:
   ```bash
   python manage.py createsuperuser
   ```

## Environment variables

| Variable | Description |
|---|---|
| `DJANGO_SECRET_KEY` | Random secret key for Django |
| `DJANGO_DEBUG` | Set to `False` in production |
| `DJANGO_ALLOWED_HOSTS` | Your domain(s), comma-separated |
| `DATABASE_URL` | PostgreSQL connection string (set automatically by Render) |

## Admin panel

Visit `/admin/` and log in with a superuser account to manage users, topics, and entries.
