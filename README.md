# WORK IN PROGRESS

## 🐼 Panda Letters

Tiny SaaS for generating language-learning emails using OpenAI + Cloudflare + Python.

Panda Letters is a small but powerful SaaS project that sends users daily language-learning emails generated with AI.
It uses a modern lightweight architecture built on Cloudflare and Python.

### 📦 Features
- ✉️ Daily generated email lessons powered by OpenAI
- 🐍 Python backend (Dockerized)
- 🕸️ Cloudflare Pages for the static landing page
- ⚡ Cloudflare Workers to handle subscriptions (POST/GET API)
- 🗄️ Cloudflare D1 database to store subscribers
- 📬 MailerSend integration for email delivery
- 🐼 Cute Panda branding (optional 😄)

### 📁 Folder Structure
panda-letters/
- web/ # Cloudflare Pages static site
- workers/ # CF Workers (subscribe API, cron jobs)
- backend/ # Python email generator + Dockerfile

### 🔑 Environment Variables
Create a .env in /backend:
```
OPENAI_API_KEY=xxxxxx
MAILERSEND_API_KEY=xxxxxx
```

*MIT License — feel free to fork and modify.*