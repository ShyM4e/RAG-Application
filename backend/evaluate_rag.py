import requests
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    answer_relevancy,
    faithfulness,
    context_precision,
    context_recall
)

# =========================
# CONFIG
# =========================
API_URL = "http://localhost:8000"

# =========================
# TEST QUESTIONS
# =========================
test_cases = [
    {
        "question": "What is the main topic of this document?",
        "ground_truth": "The document discusses Java Enterprise Edition and enterprise applications."
    },
    {
        "question": "What are servlets?",
        "ground_truth": "Servlets are server-side Java components that handle HTTP requests and responses."
    },
    {
        "question": "Explain the MVC pattern",
        "ground_truth": "MVC separates an application into Model, View, and Controller components."
    },
    {
        "question": "What is JSP?",
        "ground_truth": "JSP stands for Java Server Pages used to create dynamic web pages."
    }
]

# =========================
# CALL RAG SYSTEM
# =========================
def call_rag(question):
    response = requests.post(
        f"{API_URL}/chat",
        json={"message": question},
        timeout=200
    )
    response.raise_for_status()
    data = response.json()
    return data["response"], data["contexts"]

# =========================
# BUILD RAGAS DATASET
# =========================
questions = []
answers = []
contexts = []
ground_truths = []

print("Generating answers & contexts...")

for test in test_cases:
    q = test["question"]
    a, c = call_rag(q)

    questions.append(q)
    answers.append(a)
    contexts.append(c)
    ground_truths.append(test["ground_truth"])

dataset = Dataset.from_dict({
    "question": questions,
    "answer": answers,
    "contexts": contexts,
    "ground_truth": ground_truths
})

# =========================
# RUN RAGAS EVALUATION
# =========================
print("\nRunning RAGAS evaluation...\n")

results = evaluate(
    dataset,
    metrics=[
        answer_relevancy,
        faithfulness,
        context_precision,
        context_recall
    ]
)

print("=" * 70)
print("RAGAS EVALUATION RESULTS")
print("=" * 70)
print(results)
