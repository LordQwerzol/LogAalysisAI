# from enum import Enum

# class Category(Enum):
#     ERROR = "ERROR"
#     WARNING = "WARNING"
#     INFO = "INFO"
#     SECURITY_THREAT = "SECURITY_THREAT"

# class Severity(Enum):
#     LOW = "LOW"
#     MEDIUM = "MEDIUM"
#     HIGH = "HIGH"
#     CRITICAL = "CRITICAL"

# colors = {
#     (Category.ERROR, Severity.LOW): "#FFE5E5",
#     (Category.ERROR, Severity.MEDIUM): "#FFCCCC",
#     (Category.ERROR, Severity.HIGH): "#FFB3B3",
#     (Category.ERROR, Severity.CRITICAL): "#FF9999",
#     (Category.WARNING, Severity.LOW): "#FFF9E5",
#     (Category.WARNING, Severity.MEDIUM): "#FFF3CC",
#     (Category.WARNING, Severity.HIGH): "#FFEDB3",
#     (Category.WARNING, Severity.CRITICAL): "#FFE799",
#     (Category.INFO, Severity.LOW): "#E5F4FF",
#     (Category.INFO, Severity.MEDIUM): "#CCEAFF",
#     (Category.INFO, Severity.HIGH): "#B3DFFF",
#     (Category.INFO, Severity.CRITICAL): "#99D5FF",
#     (Category.SECURITY_THREAT, Severity.LOW): "#FFECE5",
#     (Category.SECURITY_THREAT, Severity.MEDIUM): "#FFD9CC",
#     (Category.SECURITY_THREAT, Severity.HIGH): "#FFC6B3",
#     (Category.SECURITY_THREAT, Severity.CRITICAL): "#FFB399",
# }

# print(colors[("ERROR", "LOW")])


colors = {
    ("ERROR", "LOW"): "#FFE5E5",
    ("ERROR", "MEDIUM"): "#FFCCCC",
    ("ERROR", "HIGH"): "#FFB3B3",
    ("ERROR", "CRITICAL"): "#FF9999",
    ("WARNING", "LOW"): "#FFF9E5",
    ("WARNING", "MEDIUM"): "#FFF3CC",
    ("WARNING", "HIGH"): "#FFEDB3",
    ("WARNING", "CRITICAL"): "#FFE799",
    ("INFO", "LOW"): "#E5F4FF",
    ("INFO", "MEDIUM"): "#CCEAFF",
    ("INFO", "HIGH"): "#B3DFFF",
    ("INFO", "CRITICAL"): "#99D5FF",
    ("SECURITY_THREAT", "LOW"): "#FFECE5",
    ("SECURITY_THREAT", "MEDIUM"): "#FFD9CC",
    ("SECURITY_THREAT", "HIGH"): "#FFC6B3",
    ("SECURITY_THREAT", "CRITICAL"): "#FFB399",
}

