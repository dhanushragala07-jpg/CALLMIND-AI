
import requests

url = "http://localhost:11434/api/chat"

messages = [
    {
        "role": "system",
        "content": """
        You are CALLMIND AI, a professional AI receptionist.
        You help customers with their enquiries.
        Be polite and friendly.
        Ask one question at a time.
        """
    }
]

print("================================")
print("       CALLMIND AI")
print("================================")
print("AI Receptionist is ready!")
print("Type 'exit' to stop.\n")

while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":
        print("CALLMIND: Goodbye!")
        break

    messages.append({
        "role": "user",
        "content": user_input
    })

    response = requests.post(
        url,
        json={
            "model": "qwen2.5:3b",
            "messages": messages,
            "stream": False
        }
    )

    result = response.json()

    ai_reply = result["message"]["content"]

    print("\nCALLMIND:", ai_reply, "\n")

    messages.append({
        "role": "assistant",
        "content": ai_reply
    })
