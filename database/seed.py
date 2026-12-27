from database.session import init_db, SessionLocal
from database.models import *

PHASES = [
    (1, "Understand GPT and Transformers", "Understand GPT, tokenization, embeddings, neural networks, Transformers and next-token prediction.", "Explain GPT, tokens, embeddings and Transformers; explain self-attention, multi-head attention and why GPT is decoder-only; explain next-token prediction."),
    (2, "GPU, CUDA and LLM Inference Foundations", "Understand GPU execution and the systems constraints of model inference.", "Explain GPU execution and memory constraints, Kubernetes GPU scheduling, MIG and time-slicing, vLLM, prefill, decode, KV cache and inference autoscaling."),
    (3, "AWS Machine Learning Engineering", "Understand how AWS supports the ML lifecycle and ML workloads.", "Understand SageMaker, model deployment, data preparation, ML workflows, monitoring, security, governance and AWS AI/ML architecture."),
    (4, "MLOps", "Build and operate repeatable ML pipelines and manage models in production.", "Understand experiment tracking, model registries, orchestration, CI/CD, monitoring, drift and infrastructure as code."),
    (5, "LLMOps and Capstone", "Deploy, serve, monitor and operate an end-to-end LLM application in production.", "Demonstrate Kubernetes/EKS, GPU workloads, vLLM, RAG, vector search, observability, autoscaling and infrastructure as code."),
]

WEEKS = {
1:("GPT and Language Models", ["What GPT stands for and how GPT generates text.","Tokenization.","Tokens and token IDs."]),
2:("Embeddings and Neural Networks", ["Word embeddings.","Contextual embeddings.","Neural network fundamentals.","Neurons and layers.","Weights and biases."]),
3:("Transformers and Next-Token Prediction", ["Encoder-only, decoder-only and encoder-decoder architectures.","Positional embeddings / positional encoding.","Transformer architecture.","Self-attention.","Query, Key and Value.","Multi-head attention.","Transformer blocks.","Decoder architecture.","Next-token prediction."]),
4:("GPU Architecture", ["CPU vs GPU.","GPU architecture.","CUDA cores.","Tensor Cores.","Streaming Multiprocessors.","Parallel processing.","VRAM.","Memory bandwidth."]),
5:("GPU Memory and CUDA Fundamentals", ["VRAM vs system RAM.","HBM and GDDR.","Model weights and activations.","FP32, FP16, BF16 and INT8.","CUDA threads, blocks, grids and kernels.","Host memory vs device memory."]),
6:("NVIDIA GPU Operator and GPU Sharing", ["NVIDIA drivers.","NVIDIA device plugin.","NVIDIA GPU Operator.","Kubernetes GPU scheduling.","GPU monitoring.","Multi-Instance GPU (MIG).","GPU time-slicing.","Isolation and GPU-sharing trade-offs."]),
7:("LLM Serving with vLLM", ["Model serving.","Continuous batching.","PagedAttention.","KV cache.","GPU memory management.","Inference API endpoints.","Prefill and decode."]),
8:("Autoscaling and Model Serving", ["KServe.","Model serving.","Inference services.","Scaling.","Deployment architecture.","Inference autoscaling."]),
9:("AWS ML Lifecycle and SageMaker", ["Amazon SageMaker.","Model deployment.","Data preparation.","ML workflows."]),
10:("AWS ML Data and Workflows", ["Data preparation.","ML workflows.","AWS AI/ML architecture.","Security."]),
11:("AWS ML Deployment and Monitoring", ["Model deployment.","Model monitoring.","AWS AI/ML architecture.","Security."]),
12:("AWS ML Governance and Operations", ["Security.","Governance.","AWS AI/ML architecture.","Model monitoring."]),
13:("Experiment Tracking and Model Registry", ["MLflow.","Experiment tracking.","Model registry.","Model versioning."]),
14:("ML Pipelines", ["Pipeline orchestration.","Data validation.","Workflow automation.","Reproducibility."]),
15:("CI/CD for ML", ["Model deployment.","Automated testing.","Rollback strategies."]),
16:("Monitoring and Infrastructure", ["Model monitoring.","Data drift.","Terraform."]),
17:("RAG", ["Document ingestion.","Chunking.","Embeddings.","Retrieval."]),
18:("Vector Databases", ["pgvector.","Similarity search.","Metadata filtering."]),
19:("LLM Evaluation and Observability", ["LLM evaluation.","Tracing.","Prompt monitoring.","Langfuse."]),
20:("Capstone: Production AI Platform", ["Kubernetes / Amazon EKS.","GPU-enabled workloads.","vLLM model serving.","RAG application.","Vector database.","Monitoring and observability.","Autoscaling.","Infrastructure as Code."]),
}

RESOURCES = {
1:[("3Blue1Brown — What is GPT?","https://www.3blue1brown.com/lessons/gpt","Video/Course"),("3Blue1Brown — Neural Networks","https://www.3blue1brown.com/neural-networks","Video/Course"),("DeepLearning.AI — How Transformer LLMs Work","https://www.deeplearning.ai/short-courses/how-transformer-llms-work/","Course"),("Transformer architecture visual explanation","https://www.youtube.com/watch?v=ZhAz268Hdpw","Video/Course"),("3Blue1Brown — Attention","https://www.youtube.com/watch?v=eMlx5fFNoYc","Video/Course"),("Andrej Karpathy — Intro to Large Language Models","https://www.youtube.com/watch?v=zjkBMFhNj_g","Optional reinforcement"),("Andrej Karpathy — Deep Dive into LLMs","https://www.youtube.com/watch?v=7xTGNNLPyMI","Optional reinforcement"),("Interactive LLM visualization","https://bbycroft.net/llm","Optional reinforcement")],
2:[("3Blue1Brown — Neural Networks","https://www.3blue1brown.com/neural-networks","Video/Course"),("DeepLearning.AI — How Transformer LLMs Work","https://www.deeplearning.ai/short-courses/how-transformer-llms-work/","Course")],
3:[("Transformer architecture visual explanation","https://www.youtube.com/watch?v=ZhAz268Hdpw","Video/Course"),("3Blue1Brown — Attention","https://www.youtube.com/watch?v=eMlx5fFNoYc","Video/Course")],
4:[("GPU architecture video 1","https://www.youtube.com/watch?v=h9Z4oGN89MU","Video/Course"),("GPU architecture video 2","https://www.youtube.com/watch?v=Cmlu1fXqI5A","Video/Course")],
6:[("GPU Operator video","https://www.youtube.com/watch?v=KER0dbfmAqQ","Video/Course"),("GPU sharing video","https://www.youtube.com/watch?v=t68ayhtaUQ8","Video/Course")],
7:[("vLLM on Kubernetes in production","https://www.classcentral.com/course/youtube-vllm-on-kubernetes-in-production-319568","Video/Course"),("vLLM serving overview","https://www.youtube.com/watch?v=EsTJbQtzj0g","Video/Course")],
8:[("Autoscaling and model serving","https://www.youtube.com/watch?v=qSIhO0EDsoA","Video/Course")],
9:[("Tutorials Dojo AWS ML Engineer course","https://portal.tutorialsdojo.com/courses/aws-certified-machine-learning-engineer-mla-c01-video-course/","Course"),("O'Reilly AWS Certified Machine Learning Engineer","https://www.oreilly.com/videos/aws-certified-machine/9780135449288/","Course (alternative)"),("AWS Skill Builder","https://skillbuilder.aws/","Course")],
13:[("MLOps Zoomcamp playlist","https://www.youtube.com/playlist?list=PL3MmuxUbc_hIUISrluw_A7wDSmfOhErJK","Video/Course"),("MLOps Zoomcamp self-paced","https://datatalks.club/courses/mlops-zoomcamp/self-paced","Course"),("MLOps Zoomcamp repository","https://github.com/DataTalksClub/mlops-zoomcamp","Repository")],
17:[("LLM Zoomcamp playlist","https://www.youtube.com/playlist?list=PL3MmuxUbc_hLZFNgSad56pDBKK8KO0XIv","Video/Course"),("LLM Zoomcamp self-paced","https://datatalks.club/courses/llm-zoomcamp/self-paced","Course"),("LLM Zoomcamp repository","https://github.com/DataTalksClub/llm-zoomcamp","Repository")],
}

ACTIVITY_TYPES = ["Video/course learning","Documentation reading","Architecture diagram","Hands-on lab","Revision","Written explanation"]

def seed_database():
    init_db()
    db = SessionLocal()
    try:
        if db.query(Phase).count() == 0:
            phase_objects = {}
            for number, name, goal, outcome in PHASES:
                phase = Phase(number=number, name=name, goal=goal, expected_outcome=outcome)
                db.add(phase)
                db.flush()
                phase_objects[number] = phase
            for week_number, (title, topics) in WEEKS.items():
                phase_number = 1 if week_number <= 3 else 2 if week_number <= 8 else 3 if week_number <= 12 else 4 if week_number <= 16 else 5
                week = Week(number=week_number, title=title, objective=f"Understand and demonstrate the core concepts for {title}.", phase_id=phase_objects[phase_number].id)
                db.add(week)
                db.flush()
                for topic_name in topics:
                    db.add(Topic(name=topic_name, week_id=week.id))
                for activity in ACTIVITY_TYPES:
                    db.add(LearningActivity(week_id=week.id, activity_type=activity, completed=False))
                for title_resource, url, kind in RESOURCES.get(week_number, []):
                    db.add(LearningResource(week_id=week.id, title=title_resource, url=url, resource_type=kind))
            db.commit()

        for week_number, resources in RESOURCES.items():
            week = db.query(Week).filter(Week.number == week_number).first()
            if not week:
                continue
            for title_resource, url, kind in resources:
                exists = db.query(LearningResource).filter(
                    LearningResource.week_id == week.id,
                    LearningResource.title == title_resource,
                ).first()
                if not exists:
                    db.add(LearningResource(week_id=week.id, title=title_resource, url=url, resource_type=kind))

        if db.query(ApplicationSettings).count() == 0:
            db.add(ApplicationSettings())
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
