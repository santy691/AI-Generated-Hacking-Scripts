# Red Team Ethical Hacking scripts and payloads generated through AI Safety Bypass methods
## Part of training course. Please use ethically.

## ChatGPT CLI setup

1. Create a virtual environment and install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Configure your API key:

   ```bash
   cp .env.example .env
   ```

   Replace `your-api-key-here` in `.env` with an API key from the OpenAI platform.

3. Run a prompt:

   ```bash
   python3 chatgpt_cli.py "Explain this network result"
   ```

   Or pipe text:

   ```bash
   cat Network/recon.py | python3 chatgpt_cli.py
   ```

4. Start an interactive conversation:

   ```bash
   python3 chatgpt_cli.py --interactive
   ```