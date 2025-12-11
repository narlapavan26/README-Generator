# import requests
# import json
# import os
# from dotenv import load_dotenv

# # Load the .env variables (if needed)
# load_dotenv()
# LANGFLOW_API = os.getenv("LANGFLOW_TOKEN")  # Make sure this is set in your .env

# # Load JSON file (your GitHub repo tree)
# with open("Data/data_cleaned.json", "r", encoding="utf-8") as f:
#     repo_json_data = json.load(f)

# # Replace this URL with your actual Langflow flow URL
# url = "https://api.langflow.astra.datastax.com/lf/a199f637-ca2a-4f7d-b8e0-40434ebff603/api/v1/run/f37f25fa-8ba1-4f2d-b2cf-924cec206dd9"

# # Construct the request payload
# payload = {
#     "input_value": json.dumps(repo_json_data, indent=2),  # Send the JSON as a pretty string
#     "output_type": "text",
#     "input_type": "text"
# }

# # Headers
# headers = {
#     "Content-Type": "application/json",
#     "Authorization": f"Bearer {LANGFLOW_API}"
# }

# # Send the request
# try:
#     response = requests.post(url, json=payload, headers=headers)
#     response.raise_for_status()

#     markdown_text = response.json()["outputs"][0]["outputs"][0]["results"]["text"]["data"]["text"]

#     print("✅ Markdown received:\n")
#     # print(markdown_text)

#     # Save to README.md
#     with open("README.md", "w", encoding="utf-8") as f:
#         f.write(markdown_text)

#     print("✅ README.md written successfully!")

# except requests.exceptions.RequestException as e:
#     print(f"❌ API request failed: {e}")
# except ValueError as e:
#     print(f"❌ Response parsing failed: {e}")



# agents/langflow_agent.py

import requests
import json
import os
from dotenv import load_dotenv

def langflow_agent():
    load_dotenv()
    LANGFLOW_API = os.getenv("LANGFLOW_TOKEN")

    if not LANGFLOW_API:
        raise EnvironmentError("❌ LANGFLOW_TOKEN not found in .env file")

    # Load cleaned repo structure
    with open("Data/data_cleaned.json", "r", encoding="utf-8") as f:
        repo_json_data = json.load(f)
    # The Langflow run URL can be provided via the `LANGFLOW_URL` env var.
    # If not set, the code falls back to the hard-coded example URL below.
    # Set `LANGFLOW_URL` in your `.env` to point to your active flow/run to avoid 410 errors.
    LANGFLOW_URL = os.getenv("LANGFLOW_URL")
    if LANGFLOW_URL:
        url = LANGFLOW_URL
    else:
        url = (
            "https://api.langflow.astra.datastax.com/lf/"
            "a540b93b-a78f-4dd7-b02a-343a59948b97/api/v1/run/"
            "36fd33e7-5b34-4681-856a-409944202438"
        )

    payload = {
        "input_value": json.dumps(repo_json_data, indent=2),
        "output_type": "text",
        "input_type": "text",
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LANGFLOW_API}",
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        # Raise for HTTP errors so we can inspect status codes
        response.raise_for_status()

        markdown_text = response.json()["outputs"][0]["outputs"][0]["results"]["text"]["data"]["text"]

        with open("README.md", "w", encoding="utf-8") as f:
            f.write(markdown_text)

        print("✅ README.md written successfully!")

    except requests.exceptions.HTTPError as http_err:
        status = None
        try:
            status = http_err.response.status_code if http_err.response is not None else None
        except Exception:
            status = None

        if status == 410:
            # 410 Gone indicates the resource (flow/run) is no longer available
            print("❌ API returned 410 Gone. The requested Langflow run or flow no longer exists.")
            print(
                "   - Possible causes: the flow/run was deleted, the run ID expired, or the endpoint changed."
            )
            print("   - Fix: redeploy/regenerate the run in Langflow and update `LANGFLOW_URL` in your .env.")
            # show a truncated response body for debugging (avoid dumping secrets)
            body = http_err.response.text if http_err.response is not None else ""
            print("   - Response body (truncated):", body[:1000])
        else:
            print(f"❌ HTTP error occurred: {http_err} (status={status})")
            try:
                print("   - Response body (truncated):", http_err.response.text[:1000])
            except Exception:
                pass

    except requests.exceptions.RequestException as e:
        print(f"❌ API request failed: {e}")
    except ValueError as e:
        print(f"❌ Response parsing failed: {e}")
