# 1. Generate example data (already set up)
python scripts/quickstart.py

# 2. Fine-tune a model
python scripts/train.py \
  --graph-path data/example_causal_graph.json \
  --model-name meta-llama/Llama-2-7b \
  --output-dir ./models/atlas_ai_v1

# 3. Run inference (3 options)
# Option A: Interactive CLI
python scripts/infer.py --model-path ./models/atlas_ai_v1 --interactive

# Option B: Python API
python -c "from atlas_ai import CausalReasoner; model = CausalReasoner.from_pretrained('./models/atlas_ai_v1'); print(model.reason('Why did transformers become necessary?'))"

# Option C: REST API
python -c "from atlas_ai.api import run_api_server; run_api_server('./models/atlas_ai_v1')"
# Then visit http://localhost:8000/docs