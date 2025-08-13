from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, AutoModelForCausalLM
import torch

def download_model(model_name):
    print(f"Downloading and caching model: {model_name}")
    # Load tokenizer and model to cache them locally
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    if "gpt-j" in model_name:
        model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.float32)
    else:
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    print(f"Model {model_name} downloaded and cached successfully.")

if __name__ == "__main__":
    models = ["facebook/bart-large-cnn", "EleutherAI/gpt-j-6B"]
    for model_name in models:
        download_model(model_name)
