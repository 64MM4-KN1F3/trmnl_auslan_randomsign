# 🤟 TRMNL Auslan Random Sign

A [TRMNL](https://trmnl.com/) plugin that displays a random [Auslan](https://en.wikipedia.org/wiki/Auslan) (Australian Sign Language) sign on your e-ink device. Each refresh shows a new sign with its English word, instructional image, and description.

Data sourced from [signplanet.net](https://signplanet.net).

## How It Works

```
┌──────────────────┐     scrape      ┌──────────────────┐
│  GitHub Actions  │ ──────────────► │  signplanet.net   │
│  (every 6 hrs)   │ ◄────────────── │  /explore/random  │
└───────┬──────────┘    sign data    └──────────────────┘
        │
        │ POST webhook
        ▼
┌──────────────┐     render     ┌──────────────────┐
│  TRMNL API   │ ─────────────► │  TRMNL Device    │
│  (webhook)   │                │  (e-ink display)  │
└──────────────┘                └──────────────────┘
```

1. A scheduled GitHub Action runs `main.py` every 6 hours
2. The script scrapes a random sign from signplanet.net
3. Parses the sign's English word, instructional image, and description
4. Pushes the data to your TRMNL device via the webhook API
5. TRMNL renders it on the e-ink display using the Liquid template

**No server required** — runs entirely on GitHub Actions (free).

## Setup

### Prerequisites

- A GitHub account (for the scheduled Action)
- A [TRMNL](https://trmnl.com/) device with a developer account

### 1. Create a TRMNL Private Plugin

1. Go to [trmnl.com/plugin_settings?keyname=private_plugin](https://trmnl.com/plugin_settings?keyname=private_plugin)
2. Create a new private plugin with strategy: **Webhook**
3. Copy the **Webhook URL** — it looks like `https://trmnl.com/api/custom_plugins/YOUR_UUID`
4. Paste the content from `templates/full.html` into the **Markup** field
5. Save the plugin

### 2. Add the GitHub Secret

1. Go to your repo → **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
3. Name: `TRMNL_WEBHOOK_URL`
4. Value: your webhook URL from step 1
5. Click **Add secret**

### 3. Enable the Action

The scheduled workflow at `.github/workflows/push_sign.yml` runs automatically every 6 hours. To trigger it immediately:

1. Go to your repo → **Actions** → **Push Auslan Sign to TRMNL**
2. Click **Run workflow** → **Run workflow**

That's it — no local installation needed. Your TRMNL device will start showing random Auslan signs.

### Alternative: Run Locally

If you prefer to run the script yourself:

```bash
git clone https://github.com/alexweatherley/trmnl_auslan_randomsign.git
cd trmnl_auslan_randomsign

uv sync --all-groups

cp .env.example .env
# Edit .env → set TRMNL_WEBHOOK_URL

# One-shot:
uv run python main.py

# Continuous loop:
uv run python main.py --loop

# Or via cron (every 4 hours):
# 0 */4 * * * cd /path/to/trmnl_auslan_randomsign && uv run python main.py
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TRMNL_WEBHOOK_URL` | ✅ | — | Your TRMNL private plugin webhook URL |
| `REFRESH_INTERVAL_MINUTES` | ❌ | `15` | Minutes between sign updates (loop mode) |
| `SIGNPLANET_BASE_URL` | ❌ | `https://signplanet.net` | Override signplanet base URL |

## TRMNL Templates

Four layout templates are provided for different TRMNL display modes:

| Template | File | Use Case |
|----------|------|----------|
| Full Screen | `templates/full.html` | Primary standalone display |
| Half Horizontal | `templates/half_horizontal.html` | Mashup — left/right split |
| Half Vertical | `templates/half_vertical.html` | Mashup — top/bottom split |
| Quadrant | `templates/quadrant.html` | Mashup — quarter screen |

### Template Variables

These Liquid variables are available in the TRMNL markup editor:

| Variable | Example | Description |
|----------|---------|-------------|
| `{{ word }}` | `please` | Sign word (lowercase) |
| `{{ word_display }}` | `Please` | Sign word (title case) |
| `{{ image_url }}` | `https://...` | Instructional image URL |
| `{{ description }}` | `Start with hand flat...` | How to perform the sign |
| `{{ sign_url }}` | `https://signplanet.net/sign/585` | Link to source page |

## Development

```bash
# Run tests
uv run pytest tests/ -v

# Run with debug logging
LOG_LEVEL=DEBUG uv run python main.py
```

## Attribution

- Sign data from [signplanet.net](https://signplanet.net) © Bilby Publishing & Consulting Pty. Ltd.
- Built for [TRMNL](https://trmnl.com/) e-ink devices

## License

MIT
