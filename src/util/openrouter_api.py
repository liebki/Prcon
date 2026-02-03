"""OpenRouter API communication for LLM interactions."""

import requests


def fetch_free_models():
    """Fetch free text models from OpenRouter."""
    api_url = "https://openrouter.ai/api/v1/models"
    models = []

    seen = set()
    
    def is_text_modalities(item):
        """Check for text input and output."""
        architecture = item.get("architecture", {})
        input_modalities = architecture.get("input_modalities", [])
        
        output_modalities = architecture.get("output_modalities", [])
        if not input_modalities or not output_modalities:
            return True
        
        return "text" in input_modalities and "text" in output_modalities

    def pricing_all_zero(pricing):
        """Return True if all pricing fields are zero or missing."""
        if not isinstance(pricing, dict) or not pricing:
            return False
        
        for value in pricing.values():
            try:
                if float(value) != 0:
                    return False
            except Exception:
                return False
        return True

    def is_free_item(item):
        """Check if item is free by id or pricing."""
        model_id = item.get("id", "")
        name = item.get("name", "")

        if model_id.endswith(":free"):
            return True
        if "(free)" in name.lower():
            return True
        
        pricing = item.get("pricing", {})
        return pricing_all_zero(pricing)

    try:
        response = requests.get(api_url, timeout=15)
        response.raise_for_status()

        data = response.json()
        items = data.get("data", [])

        for item in items:
            model_id = item.get("id")
            if not model_id:
                continue
            if not is_text_modalities(item):
                continue
            if not is_free_item(item):
                continue
            if model_id in seen:
                continue
            seen.add(model_id)
            models.append(model_id)

        if models:
            return models
    except Exception:
        pass

    return []


def send_llm_request(api_key, model, user_prompt, system_prompt=None):
    """Send a request to OpenRouter and return the response text."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    payload = {
        "model": model,
        "messages": messages,
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()

    data = response.json()
    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")

    return content.strip()
