import os

class Config:
    GOOGLE_API_KEY = ""

    @staticmethod
    def load():
        config_path = os.path.join(os.path.dirname(__file__), "config.txt")

        if not os.path.exists(config_path):
            raise FileNotFoundError("config.txt not found! Please create the file.")

        with open(config_path, "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line:
                    key, value = line.strip().split("=", 1)

                    if key == "GOOGLE_API_KEY":
                        Config.GOOGLE_API_KEY = value.strip()
