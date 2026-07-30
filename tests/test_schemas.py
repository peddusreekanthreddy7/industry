import json
from pathlib import Path
from jsonschema import Draft202012Validator

def test_schemas_are_valid():
 for p in Path('schemas').glob('*.json'): Draft202012Validator.check_schema(json.loads(p.read_text()))
