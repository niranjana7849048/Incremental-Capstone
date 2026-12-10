
import configparser
from pathlib import Path


class PropertyUtil:

    @staticmethod
    def get_property_string():
        config = configparser.ConfigParser()
        property_file = Path(__file__).with_name("db.properties")

        if not property_file.exists():
            raise FileNotFoundError(
                f"Database property file not found: {property_file}"
            )

        config.read(property_file)

        if "database" not in config:
            raise ValueError("Database configuration section is missing.")

        settings = config["database"]

        hostname = settings.get("hostname", "").strip()
        database = settings.get("database", "").strip()
        port = settings.get("port", "").strip()
        authentication = settings.get("authentication", "").strip().lower()

        if not hostname or not database:
            raise ValueError("Hostname and database are required.")

        if authentication != "windows":
            raise ValueError("Unsupported authentication method.")

        server = hostname

        if port:
            server = f"{hostname},{port}"

        connection_string = (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            f"SERVER={server};"
            f"DATABASE={database};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )

        return connection_string
