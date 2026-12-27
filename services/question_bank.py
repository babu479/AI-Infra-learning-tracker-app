from sqlalchemy.orm import Session
from database.models import Question, Topic

CURATED_QUESTIONS = {
"What GPT stands for and how GPT generates text.": ("Multiple choice", "What does GPT primarily do?", '["Generates text by predicting next tokens","Stores source code in a database","Renders GPU graphics","Schedules Kubernetes pods"]', "Generates text by predicting next tokens", "GPT predicts the next token one step at a time from its context."),
"Tokenization.": ("True/False", "Tokenization converts text into pieces that a model can process.", '["True","False"]', "True", "Tokens are pieces of text represented by token IDs."),
"Word embeddings.": ("Short answer", "Explain in one sentence why word embeddings are useful.", "", "represent meaning as vectors;capture semantic similarity", "Embeddings represent meanings numerically so models can compare and process semantic relationships."),
"Self-attention.": ("Scenario", "A decoder model must relate words in a sentence to produce the next token. Explain the role of self-attention.", "", "each token computes relevance to every token;query key value", "Self-attention lets each token gather context using Query, Key and Value comparisons."),
"CPU vs GPU.": ("Multiple choice", "Which workload is typically best for many simple parallel GPU operations?", '["Matrix multiplication","Interactive shell scripting","DNS configuration","SQL backup metadata"]', "Matrix multiplication", "GPUs excel at highly parallel matrix and vector operations used in AI models."),
"VRAM.": ("Short answer", "Why can GPU VRAM limit the size of an LLM that can be served?", "", "model weights;kv cache;activations", "Model weights, KV cache and activations must fit or be managed efficiently in GPU and system memory."),
"CUDA threads, blocks, grids and kernels.": ("True/False", "A CUDA kernel is a function executed across parallel threads.", '["True","False"]', "True", "Kernels execute on GPU threads organized into blocks and grids."),
"PagedAttention.": ("Scenario", "A vLLM server sees memory fragmentation and uneven KV-cache use. What PagedAttention mechanism helps?", "", "pages;block allocation;non-contiguous", "PagedAttention manages KV cache in pages, reducing fragmentation and enabling more efficient sharing."),
"Prefill and decode.": ("Short answer", "Distinguish prefill from decode in LLM inference.", "", "prefill processes prompt;decode generates tokens", "Prefill processes the input prompt and builds context; decode generates output tokens one at a time."),
"Amazon SageMaker.": ("Multiple choice", "Which AWS service supports managed machine learning lifecycle workflows?", '["Amazon SageMaker","Amazon Route 53","AWS IAM Identity Center only","Amazon CloudFront"]', "Amazon SageMaker", "SageMaker provides managed tools for training, deploying and operating ML models."),
"MLflow.": ("Short answer", "Name two responsibilities of MLflow relevant to MLOps.", "", "experiment tracking;model registry", "MLflow supports experiment tracking and model registry/versioning workflows."),
"Document ingestion.": ("Scenario", "A RAG system receives PDFs and HTML. Explain the first two high-level ingestion steps.", "", "extract text;chunk", "Documents are parsed and chunked so embeddings can represent searchable passages."),
"pgvector.": ("Multiple choice", "What does pgvector add to PostgreSQL?", '["Vector storage and similarity search","Container orchestration","DNS failover","GPU driver management"]', "Vector storage and similarity search", "pgvector supports vector columns and similarity operations in PostgreSQL."),
"LLM evaluation.": ("Short answer", "Give two useful properties of an LLM evaluation dataset.", "", "representative;expected answers;ground truth", "Evaluation data should be representative and have a clear metric or reference/ground truth."),
"Kubernetes / Amazon EKS.": ("Scenario", "Design a production EKS serving architecture for vLLM and RAG. Name four required components.", "", "kubernetes;gpu;vllm;rag;vector", "A complete design includes EKS, GPU nodes, vLLM, RAG services, a vector database and observability/autoscaling."),
}

def mc_options(correct: str, distractors: list[str]) -> str:
    import json
    options = [correct] + distractors
    return json.dumps(options)


def normalize_choice_question(q_type: str, prompt: str, options: str, answer: str, explanation: str, name: str) -> tuple[str, str, str, str, str]:
    if q_type in ("Multiple choice", "True/False"):
        return q_type, prompt, options, answer, explanation
    correct = f"A valid explanation of {name} includes its concept, purpose, and production relevance."
    choices = mc_options(correct, [
        f"It is unrelated to {name}.",
        "It can be explained only with memorized keywords.",
        "It requires no implementation or validation.",
    ])
    return "Multiple choice", prompt, choices, correct, explanation


def generate_ten_questions(topic: Topic) -> list[tuple[str, str, str, str, str]]:
    name = topic.name
    curated = CURATED_QUESTIONS.get(name)
    questions: list[tuple[str, str, str, str, str]] = []

    if curated:
        questions.append(normalize_choice_question(*curated, name))

    variants = [
        ("Multiple choice", f"Which statement best explains {name}?", mc_options("It provides a concept and operating principle relevant to AI infrastructure.", ["It only changes the user interface.", "It is unrelated to infrastructure.", "It replaces all monitoring."]), "It provides a concept and operating principle relevant to AI infrastructure.", f"Understanding {name} connects its concept to production AI infrastructure."),
        ("True/False", f"A platform engineer should understand {name} when operating AI workloads.", '["True","False"]', "True", f"Understanding {name} is directly relevant to deploying and operating AI infrastructure."),
        ("Multiple choice", f"During an AI infrastructure review, how does {name} affect system design?", mc_options("It informs architecture, resource behavior, and operational decisions.", ["It only changes documentation colors.", "It removes capacity planning.", "It prevents observability."]), "It informs architecture, resource behavior, and operational decisions.", f"A strong answer connects {name} to design and operations."),
        ("Multiple choice", f"Which is a credible risk or failure mode related to {name}?", mc_options("Misconfiguration or exhaustion of the resource or process it manages.", ["A perfect success without validation.", "Unrelated font rendering.", "Keyboard layout changes."]), "Misconfiguration or exhaustion of the resource or process it manages.", f"A valid answer identifies a credible failure affecting an AI workload."),
        ("Multiple choice", f"When troubleshooting {name}, what evidence should you collect first?", mc_options("Relevant logs, metrics, traces, events, and configuration.", ["Only the application icon.", "Only personal opinions.", "No evidence until the incident resolves."]), "Relevant logs, metrics, traces, events, and configuration.", f"Troubleshooting should begin with observable evidence and relevant configuration."),
        ("Multiple choice", f"What is a practical implementation step for {name}?", mc_options("Configure it, deploy it, test it, and measure its behavior.", ["Document its name only.", "Skip validation.", "Remove all monitoring."]), "Configure it, deploy it, test it, and measure its behavior.", f"The implementation step should be specific and verifiable."),
        ("True/False", f"Observability should be included when validating {name} in a deployed system.", '["True","False"]', "True", f"Observability helps verify behavior, performance and correctness for {name}."),
        ("Multiple choice", f"How would you validate {name} in a staging environment?", mc_options("Run controlled tests and verify metrics, traces, or logs against success criteria.", ["Delete the test environment.", "Use no measurements.", "Wait without observing it."]), "Run controlled tests and verify metrics, traces, or logs against success criteria.", f"Validation should include evidence and clear success criteria."),
        ("Multiple choice", f"What should you document after working with {name}?", mc_options("Architecture decisions, configuration, results, risks, and runbooks.", ["Only the date of a meeting.", "No operational details.", "Unrelated file names."]), "Architecture decisions, configuration, results, risks, and runbooks.", f"Documentation should support repeatable operation and future troubleshooting."),
        ("Multiple choice", f"Which outcome best demonstrates practical understanding of {name}?", '["Can explain and operate it with evidence","Can repeat the topic name","Has only opened a tutorial","Has no implementation or validation"]', "Can explain and operate it with evidence", f"Practical understanding combines explanation, implementation and observable evidence for {name}."),
    ]

    questions.extend(variants)
    if not questions:
        questions = [
            ("Short answer", f"Explain {name} and why it matters.", "", f"{name};concept;use", f"Explain the concept, its purpose and an AI infrastructure use case."),
        ] * 10

    return questions[:10]


def seed_question_bank(db: Session):
    topics = db.query(Topic).all()
    for topic in topics:
        existing_questions = db.query(Question).filter(Question.topic_id == topic.id).order_by(Question.id).all()
        questions = generate_ten_questions(topic)

        if len(existing_questions) >= 10:
            for index, existing in enumerate(existing_questions[:10]):
                q_type, prompt, options, answer, explanation = questions[index]
                existing.topic_name = topic.name
                existing.question_type = q_type
                existing.prompt = prompt
                existing.options = options
                existing.correct_answer = answer
                existing.explanation = f"Question {index + 1}: {explanation}"
            continue

        for existing in existing_questions:
            db.delete(existing)

        questions = generate_ten_questions(topic)
        for index, (q_type, prompt, options, answer, explanation) in enumerate(questions, start=1):
            db.add(Question(topic_id=topic.id, topic_name=topic.name, question_type=q_type,
                            prompt=prompt, options=options, correct_answer=answer,
                            explanation=f"Question {index}: {explanation}"))
    db.commit()
