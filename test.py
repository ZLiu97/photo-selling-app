import requests

url = "http://127.0.0.1:5000/upload"
with open(r"C:\Users\Bunny Liu\Desktop\amazon_sagemaker.png", "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files)

    print(response.status_code)
    print(response.text)