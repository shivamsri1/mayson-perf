## Mayson Performance Tests

This repo holds the Locust scenarios used for exercising key Mayson APIs.  

- `locust_single_api.py` fires one configurable endpoint defined in `config/apis.json`.
- `locust_full_flow.py` covers the full signup/login OTP flow (requires a working `utils.yopmail` helper).

### Running the single-API scenario

```
locust -f locust_single_api.py --headless -u 1 -r 1 -t 10s --host https://api.beemerbenzbentley.site
```

> The command above targets the `workspace_list` endpoint by default.  
> Update `API_TO_TEST` in `locust_single_api.py` or tweak `config/apis.json` to hit other routes or hosts.

To run against a **local** API instead, start your API (for example on `http://localhost:8000`) and then run:

```bash
locust -f locust_single_api.py --headless -u 1 -r 1 -t 10s --host http://localhost:8000
```

### Notes

- APIs currently expect full payloads; running without valid data may return HTTP 4xx responses even though Locust itself ran successfully.
- Ensure the host you pass matches the base URLs in `config/url.py` to avoid 404s.

