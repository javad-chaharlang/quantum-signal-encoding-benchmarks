import json

from qseb.audio.qrma_scaling import evaluate_scaling

print(json.dumps(evaluate_scaling(), indent=2))
