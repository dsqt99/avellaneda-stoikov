import yaml
import os

class ConfigLoader:
    def __init__(self, config_path="config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self):
        """Loads configuration from a YAML file."""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, "r") as f:
            try:
                config = yaml.safe_load(f)
                return config
            except yaml.YAMLError as e:
                raise ValueError(f"Error parsing config file: {e}")

    def get_exchange_config(self):
        return self.config.get("exchange", {})

    def get_strategy_config(self):
        return self.config.get("strategy", {})

    def validate_config(self):
        """Basic validation of required fields."""
        exchange = self.get_exchange_config()
        if not exchange.get("api_key") or exchange.get("api_key") == "YOUR_API_KEY":
            print("Warning: API Key not set properly.")
        if not exchange.get("api_secret") or exchange.get("api_secret") == "YOUR_API_SECRET":
            print("Warning: API Secret not set properly.")
        
        strategy = self.get_strategy_config()
        required_strategy_params = ["gamma", "sigma", "k"]
        for param in required_strategy_params:
            if param not in strategy:
                raise ValueError(f"Missing strategy parameter: {param}")
        return True
