"""JSON persistence helpers used by the management classes."""

import json
import os


class DataStoreError(Exception):
    """Raised when a JSON data file cannot be read or written safely."""


class JsonFileStore:
    """Read and write a JSON list of records."""

    def __init__(self, file_path):
        self.file_path = file_path
        directory = os.path.dirname(os.path.abspath(file_path))
        try:
            os.makedirs(directory, exist_ok=True)
            if not os.path.exists(file_path):
                self.write_records([])
        except OSError as error:
            raise DataStoreError("Unable to create data file: {}".format(error))

    def read_records(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as data_file:
                records = json.load(data_file)
        except json.JSONDecodeError as error:
            raise DataStoreError(
                "Invalid JSON in {}: {}".format(self.file_path, error)
            )
        except OSError as error:
            raise DataStoreError(
                "Unable to read {}: {}".format(self.file_path, error)
            )
        if not isinstance(records, list):
            raise DataStoreError(
                "{} must contain a JSON list.".format(self.file_path)
            )
        if any(not isinstance(record, dict) for record in records):
            raise DataStoreError(
                "{} must contain a list of JSON objects.".format(self.file_path)
            )
        return records

    def write_records(self, records):
        if not isinstance(records, list) or any(
            not isinstance(record, dict) for record in records
        ):
            raise DataStoreError("Records must be a list of dictionaries.")
        try:
            with open(self.file_path, "w", encoding="utf-8") as data_file:
                json.dump(records, data_file, indent=4, ensure_ascii=False)
        except (OSError, TypeError) as error:
            raise DataStoreError(
                "Unable to write {}: {}".format(self.file_path, error)
            )
