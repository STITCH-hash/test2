from pathlib import Path
import os
from dotenv import load_dotenv
import sys

class EnvManager:
    def __init__(self, env_file = None):
        self.env_file = env_file
        self._load_env_file()

    def reset(self, path):
        self.env_file = path
        self._load_env_file()

    def _load_env_file(self):
        load_dotenv(self.env_file)
        print(f"已加载环境文件{self.env_file}")

    def get(self, key):
        try:
            value = os.getenv(key)
            return value
        except KeyError:
            return None

    def set(self, key, value, pernament: bool = False):
        os.environ[key] = value
        print(f"已设置环境变量{key}为{value}")
        if pernament:
            self._save_to_env_file(key, value)

    def _save_to_env_file(self, key: str, value: str) -> None:
        env_path = Path(self.env_file)
        lines = []
        if env_path.exists():
            with open(env_path, 'r') as f:
                lines = f.readlines()
        key_found = False
        for i, line in enumerate(lines):
            if line.strip() and not line.startswith('#'):
                if line.split('=')[0].strip() == key:
                    lines[i] = f"{key}={value}\n"
                    key_found = True
                    break
        if not key_found:
            lines.append(f"{key}={value}\n")
        with open(env_path, 'w') as f:
            f.writelines(lines)
        print(f"已保存到: {self.env_file}")


    def check_required_env(self):
        pass

eM = EnvManager(os.path.join('.', 'info', 'env_file.env'))
