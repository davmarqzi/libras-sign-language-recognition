import os

# Caminhos globais do projeto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
LANDMARKS_DIR = os.path.join(BASE_DIR, "data", "landmarks")
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Configurações da IA
SEQUENCE_LENGTH = 30
