import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

response = client.chat.completions.create(
    model=os.getenv("GROQ_MODEL"),
    messages=[
        {
            "role": "system",
            "content": (
                "You are AssistIQ, an HR and IT helpdesk "
                "assistant. Give short and helpful answers. "
                "Do not invent company policies."
            )
        },
        {
            "role": "user",
            "content": "How can I reset my laptop password?"
        }
    ],
    temperature=0.2,
    max_completion_tokens=1000
)

print("AssistIQ Response:")
print(response.choices[0].message.content)