import json
import sys

print(json.dumps({"message": "Hello World", "argument": sys.argv[1] if len(sys.argv) > 1 else None}))
