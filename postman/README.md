# Postman collection

`careops.postman_collection.json` has 6 requests against the CareOps API, each with a basic test script (status code, synthetic-mode flag, red-flag note held for review).

1. Postman → Import → choose the JSON file.
2. `base_url` defaults to the live demo. For a local server run `uvicorn main:app --port 8000` and set `base_url` to `http://localhost:8000`.
3. The free Render tier sleeps; the first request can take up to ~50 seconds.

Synthetic data only. Never send real patient information.
