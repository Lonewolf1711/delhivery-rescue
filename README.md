# Dellivery NDR Rescue

Chat agent that rescues failed deliveries in English, Hinglish, Hindi and Tamil, and writes the result to the TMS.

`TMS webhook/poll → agent (rules, optional LLM) → web chat → TMS write-back → ops console`

## Run (VS Code terminal)
    pip install -r requirements.txt
    # Windows PowerShell
    $env:OPS_TOKEN="change-me"; $env:TMS_API_KEY="<sandbox key>"; $env:EVAL_HOOKS="1"
    uvicorn app.main:app --reload

On macOS/Linux use `export NAME=value`. Open http://localhost:8000, enter the ops token, type an AWB and press Start.
Settings are listed in `.env.example` (the app reads environment variables, not the file).

## Test and evaluate
    python -m pytest -q
    python -m eval.run_eval data/sample_conversations.jsonl

Copy the pilot pack's sample file into `data/` (git-ignored).

Sample score: 299/300 offline with a fake TMS. The rules were tuned on these same samples, so expect lower accuracy on unseen conversations.

## Deploy
Use the Dockerfile on any container host with a persistent disk, running one instance (rate limits and locks are in memory). After a restart, conversations started by the eval hook lose their key.

## Not built yet
Voice, per-brand config, real WhatsApp.