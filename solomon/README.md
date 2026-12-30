# Solomon v4.1 - Commercial Edition

Profit calculator, mobile web app (iOS & Android), admin profit room, and
license-key storefront. **Proprietary software - see [LICENSE](LICENSE).**

| Tier | Price | Includes |
|------|-------|----------|
| Indie | $49 | Single user, calculator, mobile app |
| Pro | $149 | Full dashboard, priority support |
| Agency White-Label | $499 | Branding removal, unlimited clients |

## Run locally

```bash
pip install -r requirements.txt
ADMIN_TOKEN=your-secret LICENSE_SECRET=your-long-secret python wsgi.py
# open http://localhost:5000
```

## Tests

```bash
pytest -q
```

## Pages

- `/` - mobile calculator (add to home screen on iOS/Android)
- `/admin.html` - issue license keys (needs `X-Admin-Token`)
- `/pricing.html` - tiers and purchase intent
- `/index.html` - landing page

## API

- `GET  /api/v3/license/tiers`
- `POST /api/v3/license/generate` (header `X-Admin-Token`) body `{"tier":"PRO"}`
- `POST /api/v3/license/verify` body `{"key":"SLM-..."}`
- `POST /api/v3/license/buy-intent` body `{"tier":"PRO","email":"a@b.co"}`
- `POST /api/v3/mobile/instant-calculator` body `{"price":25,"cost":10,"units":100}`

## Deploy (Render.com)

`render.yaml` is included. Set `ADMIN_TOKEN` and `LICENSE_SECRET` in the Render
dashboard (use strong, secret values; never commit them).

## Security notes

- License keys are HMAC-SHA256 signed; keep `LICENSE_SECRET` private.
- Purchase intents are kept in memory; connect a database and payment provider before going live.
