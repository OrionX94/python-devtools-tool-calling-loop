import os

from src.devtools_agent import AutomationRequest, run_automation


if __name__ == "__main__":
    request = AutomationRequest(repository="acme/payments", branch="main", release="release")
    result = run_automation(request)
    print(result.model_dump_json(indent=2))
