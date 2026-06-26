import torch
import torch.nn as nn
from transformers import GPT2Tokenizer, GPT2LMHeadModel
import numpy as np

class FinancialLLM:
    def __init__(self, model_name='gpt2'):
        self.tokenizer = GPT2Tokenizer.from_pretrained(model_name)
        self.model = GPT2LMHeadModel.from_pretrained(model_name)

    def zero_shot_predict(self, prompt, max_length=50):
        inputs = self.tokenizer.encode(prompt, return_tensors="pt")
        outputs = self.model.generate(inputs, max_length=max_length, num_return_sequences=1)
        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)

    def fine_tune(self, train_data, epochs=1, learning_rate=5e-5):
        self.model.train()
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=learning_rate)
        loss_fn = nn.CrossEntropyLoss()

        for epoch in range(epochs):
            total_loss = 0
            for text in train_data:
                inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
                labels = inputs.input_ids.clone()
                outputs = self.model(**inputs, labels=labels)
                loss = outputs.loss
                total_loss += loss.item()

                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

            print(f"Epoch {epoch + 1}/{epochs}, Loss: {total_loss / len(train_data)}")

    def evaluate(self, test_data):
        self.model.eval()
        total_loss = 0
        loss_fn = nn.CrossEntropyLoss()

        with torch.no_grad():
            for text in test_data:
                inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
                labels = inputs.input_ids.clone()
                outputs = self.model(**inputs, labels=labels)
                loss = outputs.loss
                total_loss += loss.item()

        avg_loss = total_loss / len(test_data)
        print(f"Evaluation Loss: {avg_loss}")
        return avg_loss

if __name__ == '__main__':
    # Initialize the model
    financial_llm = FinancialLLM()

    # Zero-shot prediction
    prompt = "What are the implications of rising interest rates on the stock market?"
    print("Zero-shot Prediction:")
    print(financial_llm.zero_shot_predict(prompt))

    # Dummy fine-tuning data
    train_data = [
        "The stock market reacts negatively to rising interest rates.",
        "Higher interest rates can lead to increased borrowing costs for companies.",
        "Investors often move to bonds when interest rates rise."
    ]

    # Fine-tune the model
    print("\nFine-tuning the model...")
    financial_llm.fine_tune(train_data, epochs=2)

    # Dummy evaluation data
    test_data = [
        "Rising interest rates can reduce consumer spending.",
        "Lower interest rates often boost the housing market."
    ]

    # Evaluate the model
    print("\nEvaluating the model...")
    financial_llm.evaluate(test_data)

    # Post fine-tuning prediction
    print("\nPost Fine-tuning Prediction:")
    print(financial_llm.zero_shot_predict(prompt))