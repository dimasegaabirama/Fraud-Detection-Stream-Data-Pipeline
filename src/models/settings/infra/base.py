from pathlib import Path

CONFIG_DIR = Path(__file__).parents[3] / "config" / "config" / "infra.yaml"

BASE_CONFIG = dict(
    env_file=".env", 
    env_file_encoding="utf-8", 
    extra="ignore", 
    yaml_file_encoding="utf-8", 
    yaml_file=CONFIG_DIR
)

if __name__ == "__main__":
    print(BASE_CONFIG)