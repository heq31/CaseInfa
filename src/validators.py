from datetime import datetime
import re

def validate_temperature(value):
    return bool(re.fullmatch(r"-?\d+(\.\d+)?", value))

def validate_date(value):
    try:
        datetime.strptime(value, "%d.%m.%Y")
        return True
    except ValueError:
        return False