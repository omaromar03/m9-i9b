import json

# Read eval questions
with open('data/eval_questions.jsonl') as f:
    for line in f:
        q = json.loads(line)
        print(f"{q['question_id']:>2}: {q['question_text']:<60} -> {q['shape']}")
